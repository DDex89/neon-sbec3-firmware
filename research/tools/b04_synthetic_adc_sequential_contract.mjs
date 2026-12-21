// Synthetic finite ADC scan model, not hardware or stock firmware qualification.
// Sample at final-aperture boundary is an idealization; old result retention on restart is a candidate policy.
function run() {
  // Standalone, synthetic finite-scan model. No register addresses, firmware or hardware interfaces.
  class Scan {
    constructor() { this.t=0; this.results=Array(8).fill(null); this.flags=0; this.complete=false; this.job=null; }
    start(channels,bits,sts) {
      if (![4,8].includes(channels.length) || ![8,10].includes(bits) || ![2,4,8,16].includes(sts))
        throw new Error("unsupported nominal parameters");
      this.flags=0; this.complete=false;
      this.job={channels:channels.slice(), bits, sample:4+sts, resolve:bits+2, pos:0, elapsed:0, held:null};
    }
    tick(inputs) {
      this.t++;
      if (!this.job) return;
      const j=this.job; j.elapsed++;
      if (j.elapsed===j.sample) {
        const v=inputs[j.channels[j.pos]];
        if (!Number.isInteger(v)||v<0||v>=2**j.bits) throw new RangeError("sample out of range");
        j.held=v;
      }
      if (j.elapsed===j.sample+j.resolve) {
        this.results[j.pos]=j.held; this.flags|=1<<j.pos;
        j.pos++;
        if(j.pos===j.channels.length){this.complete=true;this.job=null;}
        else {j.elapsed=0;j.held=null;}
      }
    }
    get busy(){return this.job!==null;}
    snapshot(){return {results:this.results.slice(),flags:this.flags,complete:this.complete,busy:this.busy};}
  }
  const counts={}; let histories=0, conversions=0, ticks=0;
  function check(k,x){if(!x)throw new Error("FAIL "+k);counts[k]=(counts[k]||0)+1;}
  function eq(a,b){return a.length===b.length&&a.every((x,i)=>x===b[i]);}
  function tick(m,inputs){m.tick(inputs);ticks++;}
  for(const bits of [8,10])for(const sts of [2,4,8,16])for(const n of [4,8])for(const repeat of [true,false])for(const seed of [0,1,63,255]){
    const max=2**bits-1, period=4+sts+bits+2;
    const channels=Array.from({length:n},(_,i)=>repeat?3:i);
    const m=new Scan(),expected=Array(8).fill(null);
    m.start(channels,bits,sts);
    check("start",m.busy&&!m.complete&&m.flags===0);
    for(let i=0;i<n;i++){
      const desired=(seed+53*i)&max, before=(desired+1)&max, after=(desired+2)&max;
      const inputs=Array(8).fill(before);
      for(let j=1;j<4+sts;j++)tick(m,inputs);
      check("before_sample",eq(m.results,expected)&&m.flags===(1<<i)-1);
      inputs[channels[i]]=desired; tick(m,inputs);
      check("sample_not_published",eq(m.results,expected)&&m.busy);
      inputs.fill(after);
      for(let j=0;j<bits+1;j++)tick(m,inputs);
      check("before_completion",eq(m.results,expected)&&m.flags===(1<<i)-1&&!m.complete);
      tick(m,inputs);expected[i]=desired;conversions++;
      check("individual_publication",eq(m.results,expected)&&m.flags===(1<<(i+1))-1);
      check("sequence_status",m.complete===(i===n-1)&&m.busy===(i!==n-1));
      check("nominal_tick_count",m.t===(i+1)*period);
    }
    tick(m,Array(8).fill(0));
    check("idle_preserves",eq(m.results,expected)&&m.complete&&!m.busy);
    histories++;
  }
  const ordinary=histories;
  let restarted=0;
  for(const bits of [8,10])for(const sts of [2,4,8,16])for(const n of [4,8])for(let cut=0;cut<n;cut++)for(const phase of [0,1]){
    const m=new Scan(),period=4+sts+bits+2, old=Array(8).fill(17), fresh=Array(8).fill(83);
    m.start(Array(n).fill(0),bits,sts);
    for(let t=0;t<cut*period+(phase?4+sts:0);t++)tick(m,old);
    conversions+=cut;
    const retained=m.results.slice();
    check("restart_precondition",m.busy&&m.flags===(1<<cut)-1);
    m.start(Array(n).fill(1),bits,sts);
    check("restart_flags",m.flags===0&&!m.complete&&m.busy);
    check("restart_retains_prior_candidate_policy",eq(m.results,retained));
    for(let t=0;t<period-1;t++)tick(m,fresh);
    check("no_old_completion",eq(m.results,retained)&&m.flags===0);
    tick(m,fresh);conversions++;
    check("new_first_completion",m.results[0]===83&&m.flags===1&&m.busy);
    for(let t=0;t<(n-1)*period;t++)tick(m,fresh);
    conversions+=n-1;
    check("new_sequence_finished",m.complete&&!m.busy&&m.flags===(1<<n)-1&&m.results.slice(0,n).every(x=>x===83));
    histories++;restarted++;
  }
  return {ordinary,restarted,histories,conversions,ticks,assertions:Object.values(counts).reduce((a,b)=>a+b,0),counts};
}
console.log(JSON.stringify(run(), null, 2));

// Synthetic continuous ADC scan contract (MC68HC16ZUM sections 8.7.5.2 and D.5.6).
// Abstract ADC ticks and prequantized inputs; no register-level access, MCU/ROM or physical timing claim.
function run(){
  // Standalone synthetic ADC state model. No MCU addresses, firmware or device access.
  class ContinuousScan{
    constructor(channels,bits,sts){
      this.channels=channels.slice();this.bits=bits;this.sampleAt=4+sts;this.period=this.sampleAt+bits+2;
      this.results=Array(8).fill(null);this.pos=0;this.phase=0;this.held=null;
      this.flags=0;this.scf=false;this.scans=0;this.t=0;
    }
    tick(input){
      this.t++;this.phase++;
      if(this.phase===this.sampleAt)this.held=input[this.channels[this.pos]];
      if(this.phase===this.period){
        this.results[this.pos]=this.held;this.flags|=1<<this.pos;this.phase=0;this.held=null;
        this.pos++;
        if(this.pos===this.channels.length){this.pos=0;this.scans++;this.scf=true;}
      }
    }
    status(){return {ccf:this.flags,scf:this.scf,next:this.pos};}
    read(i){const v=this.results[i];this.flags&=~(1<<i);return v;}
  }
  const counts={};let histories=0,conversions=0,ticks=0,scans=0;
  const ck=(k,v)=>{if(!v)throw Error("FAIL "+k);counts[k]=(counts[k]||0)+1;};
  for(const bits of [8,10])for(const sts of [2,4,8,16])for(const channels of [[2,2,2,2],[2,2,2,2,2,2,2,2],[0,1,2,3],[4,5,6,7],[0,1,2,3,4,5,6,7]])for(const readPolicy of ["none","current","previous","alternate"]){
    const n=channels.length,mask=2**bits-1,T=4+sts+bits+2;
    const m=new ContinuousScan(channels,bits,sts);
    let expected=Array(8).fill(null),flags=0;
    ck("initial_status",m.pos===0&&m.flags===0&&!m.scf);
    for(let k=0;k<3*n;k++){
      const i=k%n, round=Math.floor(k/n);
      const inputs=Array.from({length:8},(_,ch)=>(31+37*k+13*ch)&mask);
      const expectedValue=inputs[channels[i]];
      for(let t=0;t<T-1;t++){m.tick(inputs);ticks++;}
      ck("unpublished_before_completion",m.results.every((v,j)=>v===expected[j])&&m.pos===i&&m.flags===flags&&m.scf===(round>0));
      m.tick(inputs);ticks++;conversions++;
      expected[i]=expectedValue;flags|=1<<i;
      ck("single_slot_update",m.results.every((v,j)=>v===expected[j]));
      ck("counter_wrap",m.pos===(i+1)%n);
      ck("ccf_publication",m.flags===flags);
      ck("sticky_scf",m.scf===(k>=n-1));
      const st1=m.status(),st2=m.status();
      ck("status_read_no_change",JSON.stringify(st1)===JSON.stringify(st2)&&m.flags===flags);
      const slot=readPolicy==="current"?i:readPolicy==="previous"?(i+n-1)%n:readPolicy==="alternate"&&k%2===0?i:-1;
      if(slot>=0){
        ck("result_read",m.read(slot)===expected[slot]);flags&=~(1<<slot);
        ck("clear_selected_only",m.flags===flags&&m.scf===(k>=n-1));
        ck("repeat_read_retains_data",m.read(slot)===expected[slot]&&m.flags===flags);
      }
      ck("nominal_elapsed_ticks",m.t===(k+1)*T);
    }
    ck("three_sequences",m.scans===3&&m.scf&&m.pos===0);
    histories++;scans+=m.scans;
  }
  return {histories,scans,conversions,ticks,assertions:Object.values(counts).reduce((a,b)=>a+b,0),counts};
}
console.log(JSON.stringify(run(), null, 2));

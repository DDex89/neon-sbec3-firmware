// Synthetic ADC composition contract; fixed divider, finite/continuous scans and result formats.
// No MCU register map, firmware execution or device interface. Stop/restart and phase policy explicitly synthetic.
function run(){
  // Standalone ADC composition model; no physical device, firmware, or address map.
  class Adc{
    constructor(divisor,phase){this.divisor=divisor;this.phase=phase;this.clock=0;this.results=Array(8).fill(null);this.ccf=0;this.scf=false;this.job=null;this.completions=0;}
    start(config){
      this.ccf=0;this.scf=false;
      this.job={...config,channels:config.channels.slice(),index:0,age:0,held:null};
    }
    stop(){this.job=null;} // Candidate control policy; no register-level claim.
    advance(cycles,inputs){
      for(let i=0;i<cycles;i++){
        this.clock++;
        if(++this.phase!==this.divisor)continue;
        this.phase=0;
        const j=this.job;if(!j)continue;
        j.age++;
        if(j.age===4+j.sts)j.held=inputs[j.channels[j.index]];
        if(j.age===4+j.sts+j.bits+2){
          this.results[j.index]={code:j.held,bits:j.bits};
          this.ccf|=1<<j.index;this.completions++;j.age=0;j.held=null;
          if(++j.index===j.channels.length){this.scf=true;if(j.continuous)j.index=0;else this.job=null;}
        }
      }
    }
    status(){return {flags:this.ccf,done:this.scf,busy:this.job!==null,next:this.job?.index??null,phase:this.phase};}
    read(slot,format){
      const r=this.results[slot];this.ccf&=~(1<<slot);
      if(r===null)return null;
      if(format==="right")return r.code;
      const u=r.code*2**(16-r.bits);
      return format==="signed_left"?(u^32768):u;
    }
  }
  const counts={};let histories=0,conversions=0,cycles=0;
  const ck=(k,v)=>{if(!v)throw Error("FAIL "+k);counts[k]=(counts[k]||0)+1;};
  const encode=(code,bits,fmt)=>fmt==="right"?code:fmt==="unsigned_left"?code*2**(16-bits):((code-2**(bits-1))*2**(16-bits)+65536)%65536;
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  for(const prs of [3,7,15])for(const phaseKind of [0,1,2])for(const bits of [8,10])for(const sts of [2,4,8,16])for(const n of [4,8])for(const continuous of [false,true])for(const repeated of [false,true]){
    const d=2*(prs+1),phase=[0,1,d-1][phaseKind],period=4+sts+bits+2;
    const channels=Array.from({length:n},(_,i)=>repeated?2:i);
    const a=new Adc(d,phase);
    const max=2**bits-1,expected=Array(8).fill(null);
    const config={channels,bits,sts,continuous};
    let flags=0,elapsed=0,done=false;
    const move=(dt,inputs)=>{a.advance(dt,inputs);elapsed+=dt;cycles+=dt;};
    a.start(config);
    const count=n*(continuous?2:1);
    for(let k=0;k<count;k++){
      const slot=k%n,ch=channels[slot];
      const sample=(k*43+ch*19+phase)&max;
      const input=Array(8).fill((sample+1)&max);
      const sampleAt=(k*period+4+sts)*d-phase;
      const publishAt=(k+1)*period*d-phase;
      move(sampleAt-elapsed-1,input);
      ck("before_aperture",same(a.results,expected)&&a.ccf===flags);
      input[ch]=sample;move(1,input);
      input.fill((sample+2)&max);
      move(publishAt-elapsed-1,input);
      ck("before_publication",same(a.results,expected)&&a.ccf===flags);
      move(1,input);
      conversions++;expected[slot]={code:sample,bits};flags|=1<<slot;done=k>=n-1;
      ck("published_sample",same(a.results,expected));
      ck("status_boundary",a.scf===done&&a.ccf===flags&&a.status().busy===(continuous||k<count-1));
      ck("phase_boundary",a.phase===0);
      ck("position",a.status().next===(continuous||k<count-1?(slot+1)%n:null));
      const fmt=["right","unsigned_left","signed_left"][k%3];
      ck("formatted_read",a.read(slot,fmt)===encode(sample,bits,fmt));flags&=~(1<<slot);
      ck("selected_flag_clear",a.ccf===flags&&a.scf===done);
      ck("data_retained",a.read(slot,fmt)===encode(sample,bits,fmt)&&a.ccf===flags);
    }
    const saved=a.results.slice(),completed=a.completions;
    // Abort a subsequent in-flight synthetic conversion; no late publication.
    if(!continuous)a.start(config);
    move((4+sts)*d,Array(8).fill(1));
    a.stop();
    const before=a.status();
    move(2*period*d+1,Array(8).fill(3));
    ck("stopped_no_publication",same(a.results,saved)&&a.completions===completed);
    ck("stopped_status",!a.status().busy&&a.ccf===before.flags&&a.scf===before.done);
    // Restart at the existing divider phase (explicit model policy).
    const restartPhase=a.phase;
    a.start({...config,continuous:false});
    ck("restart_clean_status",a.ccf===0&&!a.scf&&a.status().busy);
    move(period*d-restartPhase-1,Array(8).fill(7));
    ck("restart_before_completion",same(a.results,saved));
    move(1,Array(8).fill(7));conversions++;
    ck("restart_new_publication",a.results[0].code===7&&a.ccf===1&&!a.scf);
    ck("absolute_clock",a.clock===elapsed);
    histories++;
  }
  return {histories,conversions,cycles,assertions:Object.values(counts).reduce((x,y)=>x+y,0),counts};
}
console.log(JSON.stringify(run(), null, 2));

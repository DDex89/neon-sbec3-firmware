// MAIN-60 standalone synthetic byte tracking; no ECU, ROM, or timing model.
import assert from 'node:assert/strict';
const step = (x,t,g) => x + g * Math.sign(t-x);
const err = (x,t) => Math.abs(x-t);
let transitions=0, adjacent=0, tight=0;
for(let x=0;x<256;x++) for(let old=0;old<256;old++) for(let t=0;t<256;t++) for(let g=0;g<2;g++) {
  const y=step(x,t,g), e=err(y,t), v=err(old,t);
  assert(y>=0 && y<=255);
  assert.equal(e,Math.max(0,err(x,t)-g));
  assert(e<=Math.max(0,err(x,old)+v-g));
  assert.equal(step(255-x,255-t,g),255-y);
  if(e===Math.max(0,err(x,old)+v-g)) tight++;
  transitions++;
  if(x<255){const delta=step(x+1,t,g)-y;assert(delta===0||delta===1);adjacent++;}
}
const profiles=[
  ['constant',i=>128], ['ramp',i=>i%256],
  ['triangle',i=>255-Math.abs(i%510-255)],
  ['stairs',i=>Math.floor(i/32)*16%256],
  ['alternating',i=>i%2?255:0],
  ['plateaus',i=>i<128?32:i<256?224:i<384?32:224]
];
const gates=[['all',i=>1],['half',i=>+(i%2===0)],['third',i=>+(i%3===0)],['burst',i=>+(i%8<4)],['none',i=>0]];
let histories=0, observations=0, boundChecks=0;const rows=[];
for(const [name,target] of profiles)for(const [gate,enabled] of gates){
  let peak=0, end=0;
  for(let initial=0;initial<256;initial++){
    let x=initial, old=target(0), bound=err(x,old), tail=0;
    for(let i=0;i<512;i++){
      const t=target(i),g=enabled(i),y=step(x,t,g);
      bound=Math.max(0,bound+err(t,old)-g);
      const e=err(y,t);
      assert(e<=bound);assert.equal(e,Math.max(0,err(x,t)-g));
      if(!g)assert.equal(y,x);
      peak=Math.max(peak,e);tail=e;x=y;old=t;observations++;boundChecks++;
    }
    end=Math.max(end,tail);histories++;
  }
  rows.push({profile:name,gate,peakError:peak,worstFinalError:end});
}
console.log(JSON.stringify({transitions,adjacent,tight,histories,observations,boundChecks,rows},null,2));

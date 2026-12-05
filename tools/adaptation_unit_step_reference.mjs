// MAIN-59 standalone synthetic unit-step mathematical model, not firmware or ECU timing.
function run(){
  const schedules=[{name:"always",enabled:i=>true},{name:"alternate",enabled:i=>i%2===0},{name:"one_in_three",enabled:i=>i%3===0},{name:"block_4_of_8",enabled:i=>i%8<4},{name:"disabled",enabled:i=>false}];
  const rows=[];
  for(const s of schedules){
    let pairs=0,observations=0,held=0,moved=0,reached=0,maxTicks=0;
    const ticks=s.name==="disabled"?16:765;
    for(let start=0;start<256;start++)for(let target=0;target<256;target++){
      let x=start,active=0,first=start===target?0:null;
      for(let i=0;i<ticks;i++){
        const enable=s.enabled(i),prev=x;
        if(enable){active++;if(x<target)x++;else if(x>target)x--;}
        const expected=start+Math.sign(target-start)*Math.min(Math.abs(target-start),active);
        if(x!==expected||x<0||x>255||Math.abs(x-prev)>1||Math.abs(x-target)>Math.abs(prev-target)||(!enable&&x!==prev))throw Error("invariant");
        observations++;
        if(x===prev)held++;else moved++;
        if(x===target&&first===null)first=i+1;
        if(first!==null&&s.name!=="disabled"){if(active!==Math.abs(target-start)&&first!==0)throw Error("settling");break;}
      }
      if(first!==null){reached++;maxTicks=Math.max(maxTicks,first);}
      if(s.name!=="disabled"&&first===null)throw Error("did not settle");
      pairs++;
    }
    rows.push({schedule:s.name,pairs,observations,held,moved,reached,maxTicks});
  }
  return {rows,observations:rows.reduce((a,b)=>a+b.observations,0),pairs:rows.reduce((a,b)=>a+b.pairs,0)};
}
console.log(JSON.stringify(run(), null, 2));

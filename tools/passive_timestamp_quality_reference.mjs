// Standalone offline row-timestamp quality reference. No ECU or hardware access.
function audit(times, limit=50){
 if(!Number.isInteger(limit)||limit<0)throw Error("invalid threshold");
 for(const t of times)if(!Number.isInteger(t)||t<0||t>4294967295)throw Error("invalid timestamp");
 let valid=0,same=0,reverse=0,gaps=0,min=null,max=null,total=0;
 for(let i=1;i<times.length;i++){
  const a=times[i-1],b=times[i];
  if(b<a){reverse++;continue;}
  const d=b-a;valid++;total+=d;min=min===null?d:Math.min(min,d);max=max===null?d:Math.max(max,d);
  if(d===0)same++;
  if(d>limit)gaps++;
 }
 return {valid,same,reverse,gaps,min,max,total};
}
function test(){
 const cases=[
 [[0,10,20,30],[3,0,0,0,10,10,30]],[[10,20,20,30],[3,1,0,0,0,10,20]],
 [[0,10,80,90],[3,0,0,1,10,70,90]],[[4294967280,4294967290,4,14],[2,0,1,0,10,10,20]],
 [[100,110,0,10],[2,0,1,0,10,10,20]],[[0,50,101],[2,0,0,1,50,51,101]],
 [[],[0,0,0,0,null,null,0]],[[1],[0,0,0,0,null,null,0]],
 [[0,0,0],[2,2,0,0,0,0,0]],[[30,20,10],[0,0,2,0,null,null,0]]];
 for(const [t,e] of cases)if(JSON.stringify(Object.values(audit(t)))!==JSON.stringify(e))throw Error("fixture mismatch");
 const bad=[[0,-1],[0,4294967296],[0,0.5],[0,NaN],[-1],[Infinity]];
 let rejected=0;
 for(const t of bad){try{audit(t)}catch(e){rejected++;}}
 if(rejected!==bad.length)throw Error("invalid input accepted");
 return {fixtures:cases.length,rejected};
}
console.log(JSON.stringify(test()));

// MAIN-57 standalone mathematical reference; no ROM, ECU, hardware or timing.
function run(){
 const D=65280;
 let transitions=0, rangeFailures=0, bracketFailures=0, progressFailures=0, distanceFailures=0, fixedFailures=0;
 for(let d=1;d<=D;d++){
  const k=Math.ceil(d/256);
  for(let c=1;c<=255;c++){
   const w=D-d,y=w+k*c,v=255+d,z=v-k*c;
   transitions+=2;
   if(y<0||y>65535||z<0||z>65535)rangeFailures++;
   if((y>>8)<(w>>8)||(y>>8)>255||(z>>8)>(v>>8)||(z>>8)<0)bracketFailures++;
   if(y<=w||z>=v)progressFailures++;
   const expected=Math.max(0,d-k*c);
   if(Math.max(0,D-y)!==expected||Math.max(0,z-255)!==expected)distanceFailures++;
  }
 }
 for(let r=0;r<256;r++)for(let c=1;c<=255;c++){
  const w=128*256+r;
  if(w+(128-(w>>8))*c!==w)fixedFailures++;
 }
 const rows=[];let evaluated=0,counterexample=null;
 for(const minimum of [1,2,16,32,64,128,192,255]){
  const variable=new Uint16Array(D+1),fixed=new Uint16Array(D+1),choice=new Uint8Array(D+1);
  let maxVariable=0,maxConstant=0,larger=0,maxExtra=0,first=null;
  for(let d=1;d<=D;d++){
   const k=Math.ceil(d/256);let best=-1,bestc=minimum;
   for(let c=minimum;c<=255;c++){
    const next=Math.max(0,d-k*c);
    if(variable[next]>best){best=variable[next];bestc=c;}
    evaluated++;
   }
   variable[d]=1+best;choice[d]=bestc;fixed[d]=1+fixed[Math.max(0,d-k*minimum)];
   maxVariable=Math.max(maxVariable,variable[d]);maxConstant=Math.max(maxConstant,fixed[d]);
   if(variable[d]>fixed[d]){larger++;if(first===null)first=d;}
   maxExtra=Math.max(maxExtra,variable[d]-fixed[d]);
  }
  rows.push({minimum,maxVariable,maxConstant,larger,maxExtra});
  if(minimum===192&&first!==null){
   const trajectory=(adaptive)=>{let d=first;const result=[];while(d>0){const c=adaptive?choice[d]:minimum;const next=Math.max(0,d-Math.ceil(d/256)*c);result.push({d,c,next});d=next;}return result;};
   counterexample={first,constant:trajectory(false),variable:trajectory(true)};
  }
 }
 if(rangeFailures||bracketFailures||progressFailures||distanceFailures||fixedFailures)throw Error("filter invariant discrepancy");
 return {transitions,rangeFailures,bracketFailures,progressFailures,distanceFailures,fixedStates:65280,fixedFailures,states:8*D,evaluated,rows,counterexample};
}
console.log(JSON.stringify(run(), null, 2));

// Ideal dual-range passive divider arithmetic, not a stock ECU circuit or calibration.
function run(){
  // Ideal passive divider with two hypothetical pull-ups, not an ECU circuit.
  const counts={};let cases=0;const stats=[];
  const ck=(k,v)=>{if(!v)throw Error(k);counts[k]=(counts[k]||0)+1;};
  for(const bits of [8,10])for(const ratio of [2,4,8,16]){
    const m=2**bits-1;
    const bounds=(code,p)=>{const lo=Math.max(0,(code-.5)/m),hi=Math.min(1,(code+.5)/m);return [p*lo/(1-lo),hi===1?Infinity:p*hi/(1-hi)];};
    let maxGap=0,better=0;
    for(let i=1;i<=1024;i++){
      const r=2**(-6+12*i/1024);
      const v1=r/(1+r),v2=r/(ratio+r);
      const c1=Math.round(m*v1),c2=Math.round(m*v2);
      const a=bounds(c1,1),b=bounds(c2,ratio);
      const lo=Math.max(a[0],b[0]),hi=Math.min(a[1],b[1]);
      const tol=1e-10*Math.max(1,r);
      ck("range1_contains",a[0]<=r+tol&&a[1]>=r-tol);
      ck("range2_contains",b[0]<=r+tol&&b[1]>=r-tol);
      ck("intersection_contains",lo<=r+tol&&hi>=r-tol);
      ck("intersection_no_wider",hi-lo<=Math.min(a[1]-a[0],b[1]-b[0])+tol);
      ck("divider_order",v1>v2&&c1>=c2);
      ck("inverse_agrees",Math.abs(v1/(1-v1)-r)<tol&&Math.abs(ratio*v2/(1-v2)-r)<tol);
      maxGap=Math.max(maxGap,(v1-v2));if(hi-lo<Math.min(a[1]-a[0],b[1]-b[0])-tol)better++;
      cases++;
    }
    stats.push({bits,ratio,points:1024,strictIntersectionImprovement:better,maxNormalizedVoltageChange:maxGap});
  }
  return {cases,assertions:Object.values(counts).reduce((a,b)=>a+b,0),counts,stats};
}
console.log(JSON.stringify(run(),null,2));

// Independent mathematical reference for nominal logger display. No ECU access or physical calibration.
function main(){
 const supplies=[4500,4750,5000,5250,5500],rows=[];
 let cases=0,rounding=0,range=0,inside=0,maxRound=0;
 for(let a=0;a<=1023;a++){
  const v=5*a/1023,p=10+(v-.5)*22.5;
  const exact=(2250*a-25*1023)/(20*1023);
  if(Math.abs(p-exact)>1e-10)throw Error("formula mismatch");
  const vRounded=Math.round(v*1000)/1000,pRounded=Math.round(p*10)/10;
  const discrepancy=Math.abs(pRounded-(10+(vRounded-.5)*22.5));
  if(discrepancy>0.06125000001)throw Error("display rounding");
  maxRound=Math.max(maxRound,discrepancy);rounding++;
  if(v>=.5&&v<=4.5)inside++;else range++;
 }
 for(const supply of supplies){
  let maxAll=0,maxInside=0;
  for(let a=0;a<=1023;a++){
    const nominal=5*a/1023,actual=supply*a/1023000;
    const delta=Math.abs(22.5*(nominal-actual));
    const oracle=22.5*Math.abs(5000-supply)*a/1023000;
    if(Math.abs(delta-oracle)>1e-10)throw Error("supply comparison");
    maxAll=Math.max(maxAll,delta);
    if(nominal>=.5&&nominal<=4.5)maxInside=Math.max(maxInside,delta);
    cases++;
  }
  rows.push({supply,maxAll,maxInside});
 }
 return {cases,rounding,inside,range,maxRound,rows,nominalCodeStepKpa:112.5/1023,nominalRange:[-1.25,111.25]};
}
console.log(JSON.stringify(main(),null,2));

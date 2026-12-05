// Standalone inverse-domain reference for documented diagnostic display arithmetic, not ECU execution.
function run(){
 const temp=new Map(),rpm=new Map(),angle=new Map();
 const add=(m,y,x)=>{if(!m.has(y))m.set(y,[]);m.get(y).push(x);};
 for(let x=0;x<256;x++){add(temp,Math.max(0,x-88),x);add(angle,x<128?x+128:x-128,x);}
 for(let x=0;x<65536;x++)add(rpm,Math.floor(x/2),x);
 let rpmErrors=0,tempErrors=0,angleErrors=0;
 for(const [y,xs] of rpm){if(xs.length!==2||xs[0]!==2*y||xs[1]!==2*y+1)rpmErrors++;}
 for(const [y,xs] of temp){if(y===0?(xs.length!==89||xs[0]!==0||xs[88]!==88):(xs.length!==1||xs[0]!==y+88))tempErrors++;}
 for(const [y,xs] of angle){if(xs.length!==1||y/2-64!==(xs[0]<128?xs[0]:xs[0]-256)/2)angleErrors++;}
 if(rpmErrors||tempErrors||angleErrors)throw Error("inverse domain mismatch");
 return {tempInputs:256,tempCodes:temp.size,tempAmbiguous:temp.get(0).length,tempRange:[-40,127],rawTemperatureRange:[-128,127],rpmInputs:65536,rpmCodes:rpm.size,rpmMultiplicity:2,rpmMaxLoss:0.125,rpmMaxDisplayed:8191.75,angleInputs:256,angleCodes:angle.size,angleRange:[-64,63.5],failures:0};
}
console.log(JSON.stringify(run(),null,2));

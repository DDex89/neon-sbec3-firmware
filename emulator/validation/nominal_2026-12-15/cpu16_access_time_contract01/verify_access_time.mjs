// Isolated synthetic access-publication ledger; no CPU, devices or physical bus phases.
function project(origin, records) {
  if (!Number.isSafeInteger(origin) || origin < 0 || !Array.isArray(records))
    throw new RangeError("invalid origin or records");
  let known = 0, unknown = 0, completed = 0, ordinal = 0;
  const rows = [];
  for (const r of records) {
    if (!r || !["completed", "incomplete", "denied"].includes(r.kind) ||
        !Array.isArray(r.accesses) || r.accesses.some(x => !["read", "write"].includes(x)))
      throw new RangeError("invalid record");
    if (r.kind === "denied") {
      if (r.duration !== 0 || r.accesses.length) throw new RangeError("invalid denial");
    } else if (r.kind === "incomplete") {
      if (r.duration !== null) throw new RangeError("unknown incomplete duration");
      unknown++;
    } else {
      completed++;
      if (r.duration === null) unknown++;
      else {
        if (!Number.isSafeInteger(r.duration) || r.duration <= 0 ||
            r.duration > Number.MAX_SAFE_INTEGER - origin - known)
          throw new RangeError("invalid duration or overflow");
        known += r.duration;
      }
    }
    const coordinate = unknown ? null : origin + known;
    const accesses = r.accesses.map(kind => ({
      ordinal: ++ordinal, kind, nominalAccessClt: null, observedAccessClt: null
    }));
    rows.push({kind:r.kind, completed, knownSubtotal:known, unknownCount:unknown,
      nominalBoundaryClt:coordinate,
      nominalRetirementClt:r.kind==="completed"?coordinate:null,
      observedClt:null, physicalClt:null, accesses});
  }
  return rows;
}
function verify() {
  const alphabet = [
    {kind:"completed",duration:4,accesses:["read"]},
    {kind:"completed",duration:6,accesses:["write","read"]},
    {kind:"completed",duration:null,accesses:["write"]},
    {kind:"incomplete",duration:null,accesses:["write","read"]},
    {kind:"denied",duration:0,accesses:[]}
  ];
  const counts={histories:0,prefixes:0,accesses:0,unknownPrefixes:0,
    incompletePrefixes:0,deniedPrefixes:0,assertions:0,rejections:0};
  function check(ok, context) {
    if (!ok) throw Error(JSON.stringify(context));
    counts.assertions++;
  }
  function visit(origin, seq) {
    const before=JSON.stringify(seq), out=project(origin,seq);
    counts.histories++;
    check(out.length===seq.length,"length");
    check(JSON.stringify(seq)===before,"input mutation");
    for (let i=0;i<seq.length;i++) {
      const prefix=seq.slice(0,i+1), r=seq[i], got=out[i];
      const missing=prefix.filter(x=>x.duration===null).length;
      const subtotal=prefix.reduce((a,x)=>a+BigInt(x.duration??0),0n);
      const expected=missing?null:Number(BigInt(origin)+subtotal);
      const priorAccesses=prefix.slice(0,-1).flatMap(x=>x.accesses).length;
      counts.prefixes++;
      if(missing)counts.unknownPrefixes++;
      if(r.kind==="incomplete")counts.incompletePrefixes++;
      if(r.kind==="denied")counts.deniedPrefixes++;
      const ctx=[origin,seq,i];
      check(got.kind===r.kind,ctx);
      check(got.completed===prefix.filter(x=>x.kind==="completed").length,ctx);
      check(BigInt(got.knownSubtotal)===subtotal,ctx);
      check(got.unknownCount===missing,ctx);
      check(got.nominalBoundaryClt===expected,ctx);
      check(got.nominalRetirementClt===(r.kind==="completed"?expected:null),ctx);
      check(got.observedClt===null&&got.physicalClt===null,ctx);
      check(got.accesses.length===r.accesses.length,ctx);
      for(let a=0;a<got.accesses.length;a++){
        const v=got.accesses[a]; counts.accesses++;
        check(v.ordinal===priorAccesses+a+1,ctx);
        check(v.kind===r.accesses[a],ctx);
        check(v.nominalAccessClt===null&&v.observedAccessClt===null,ctx);
      }
      if(i>0){
        const prev=out[i-1];
        check(prev.nominalBoundaryClt!==null||got.nominalBoundaryClt===null,ctx);
        if(r.kind==="denied")
          check(got.completed===prev.completed&&got.knownSubtotal===prev.knownSubtotal&&
                got.unknownCount===prev.unknownCount&&got.nominalBoundaryClt===prev.nominalBoundaryClt,ctx);
      }
    }
    if(seq.length<5)for(const r of alphabet)visit(origin,[...seq,r]);
  }
  for(const origin of [0,17,Number.MAX_SAFE_INTEGER-30])visit(origin,[]);
  const invalid=[
    [-1,[]],[0,null],[0,[null]],[0,[{kind:"other",duration:2,accesses:[]}]],
    [0,[{kind:"completed",duration:0,accesses:[]}]],
    [0,[{kind:"completed",duration:true,accesses:[]}]],
    [0,[{kind:"completed",duration:1.5,accesses:[]}]],
    [0,[{kind:"completed",duration:2,accesses:["other"]}]],
    [0,[{kind:"incomplete",duration:4,accesses:[]}]],
    [0,[{kind:"denied",duration:2,accesses:[]}]],
    [0,[{kind:"denied",duration:0,accesses:["write"]}]],
    [Number.MAX_SAFE_INTEGER,[alphabet[0]]],
    [Number.MAX_SAFE_INTEGER-3,[alphabet[2],alphabet[0]]]
  ];
  for(const [origin,seq] of invalid){
    let rejected=false;try{project(origin,seq)}catch(e){rejected=e instanceof RangeError}
    check(rejected,"rejection");counts.rejections++;
  }
  check(project(Number.MAX_SAFE_INTEGER-4,[alphabet[0]])[0].nominalBoundaryClt===Number.MAX_SAFE_INTEGER,"limit");
  return {status:"PASS",...counts,newCpuExecutions:0,observedClt:null,physicalClt:null};
}
console.log(JSON.stringify(verify()));

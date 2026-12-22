// Pure nominal epoch accounting. No CPU execution, peripheral access or observed clocks.
function projectEpochs(records) {
  if (!Array.isArray(records)) throw new RangeError("records");
  const seen = new Set(), rows = [];
  let epoch = null, anchor = null, known = 0, unknown = 0, completed = 0;
  for (const r of records) {
    if (!r || typeof r !== "object") throw new RangeError("record");
    if (r.kind === "begin") {
      if (typeof r.epoch !== "string" || !r.epoch || seen.has(r.epoch) ||
          !(r.anchor === null || (Number.isSafeInteger(r.anchor) && r.anchor >= 0)))
        throw new RangeError("epoch or anchor");
      seen.add(r.epoch);
      epoch = r.epoch; anchor = r.anchor; known = unknown = completed = 0;
    } else {
      if (epoch === null || r.epoch !== epoch) throw new RangeError("epoch membership");
      if (r.kind === "completed") {
        if (r.duration === null) unknown++;
        else {
          if (!Number.isSafeInteger(r.duration) || r.duration <= 0 ||
              r.duration > Number.MAX_SAFE_INTEGER - (anchor ?? 0) - known)
            throw new RangeError("duration or overflow");
          known += r.duration;
        }
        completed++;
      } else if (r.kind === "incomplete") {
        if (r.duration !== null) throw new RangeError("incomplete duration");
        unknown++;
      } else if (r.kind === "denied") {
        if (r.duration !== 0) throw new RangeError("denied duration");
      } else throw new RangeError("kind");
    }
    const coordinate = anchor === null || unknown ? null : anchor + known;
    rows.push({epoch, kind:r.kind, suppliedNominalAnchor:anchor, knownSubtotal:known,
      unknownCount:unknown, completed, epochNominalCoordinate:coordinate,
      nominalRetirementCoordinate:r.kind==="completed"?coordinate:null,
      globalCoordinate:null, observedClt:null, physicalClt:null});
  }
  return rows;
}

function verify() {
  const counts={histories:0,prefixes:0,assertions:0,epochStarts:0,
    unanchoredStarts:0,unknownCoordinates:0,unknownDurationPrefixes:0,
    multiEpochHistories:0,rejections:0};
  function check(ok, context) {
    if (!ok) throw Error(JSON.stringify(context));
    counts.assertions++;
  }
  function visit(seq, next, active, origin) {
    const original=JSON.stringify(seq), out=projectEpochs(seq);
    counts.histories++;
    if(seq.filter(r=>r.kind==="begin").length>1) counts.multiEpochHistories++;
    check(out.length===seq.length,"length");
    check(JSON.stringify(seq)===original,"input unchanged");
    for(let i=0;i<seq.length;i++){
      const prefix=seq.slice(0,i+1), current=prefix.at(-1);
      const start=prefix.map(r=>r.kind).lastIndexOf("begin");
      const first=prefix[start], ops=prefix.slice(start+1);
      const known=ops.reduce((sum,r)=>sum+BigInt(r.duration??0),0n);
      const unknown=ops.filter(r=>r.duration===null).length;
      const completed=ops.filter(r=>r.kind==="completed").length;
      const coordinate=first.anchor===null||unknown?null:Number(BigInt(first.anchor)+known);
      const got=out[i], ctx=[i,seq];
      counts.prefixes++;
      if(current.kind==="begin"){counts.epochStarts++;if(first.anchor===null)counts.unanchoredStarts++;}
      if(coordinate===null)counts.unknownCoordinates++;
      if(unknown)counts.unknownDurationPrefixes++;
      check(got.epoch===first.epoch&&got.kind===current.kind,ctx);
      check(got.suppliedNominalAnchor===first.anchor,ctx);
      check(BigInt(got.knownSubtotal)===known,ctx);
      check(got.unknownCount===unknown,ctx);
      check(got.completed===completed,ctx);
      check(got.epochNominalCoordinate===coordinate,ctx);
      check(got.nominalRetirementCoordinate===(current.kind==="completed"?coordinate:null),ctx);
      check(got.globalCoordinate===null&&got.observedClt===null&&got.physicalClt===null,ctx);
      if(current.kind==="begin") check(got.knownSubtotal===0&&got.unknownCount===0&&got.completed===0,ctx);
      else {
        const prior=out[i-1];
        check(prior.epoch===got.epoch,ctx);
        check(prior.epochNominalCoordinate!==null||got.epochNominalCoordinate===null,ctx);
        if(current.kind==="denied")check(got.knownSubtotal===prior.knownSubtotal&&
          got.unknownCount===prior.unknownCount&&got.completed===prior.completed&&
          got.epochNominalCoordinate===prior.epochNominalCoordinate,ctx);
      }
    }
    if(seq.length===5)return;
    const id="epoch-"+next;
    for(const anchor of [null,origin])visit([...seq,{kind:"begin",epoch:id,anchor}],next+1,id,origin);
    if(active!==null)for(const [kind,duration] of [
      ["completed",2],["completed",6],["completed",null],["incomplete",null],["denied",0]
    ])visit([...seq,{kind,epoch:active,duration}],next,active,origin);
  }
  for(const origin of [0,17,Number.MAX_SAFE_INTEGER-30])visit([],1,null,origin);
  const begin={kind:"begin",epoch:"A",anchor:0}, done={kind:"completed",epoch:"A",duration:2};
  const invalid=[
    null,[null],[done],[{...begin,epoch:""}],[{...begin,anchor:-1}],
    [{...begin,anchor:true}],[{...begin,anchor:undefined}],[begin,begin],
    [begin,{...done,epoch:"B"}],[begin,{...done,duration:0}],
    [begin,{...done,duration:1.5}],[begin,{...done,duration:true}],
    [begin,{kind:"incomplete",epoch:"A",duration:0}],
    [begin,{kind:"denied",epoch:"A",duration:null}],
    [begin,{kind:"reanchor",epoch:"A",anchor:20}],
    [{...begin,anchor:Number.MAX_SAFE_INTEGER-1},done],
    [{...begin,anchor:Number.MAX_SAFE_INTEGER-1},{...done,duration:null},done],
    [{...begin,anchor:null},{...done,duration:Number.MAX_SAFE_INTEGER},done],
    [begin,{kind:"begin",epoch:"B",anchor:null},done]
  ];
  for(const records of invalid){
    let rejected=false;try{projectEpochs(records)}catch(e){rejected=e instanceof RangeError}
    check(rejected,"reject invalid");counts.rejections++;
  }
  const edge=projectEpochs([{...begin,anchor:Number.MAX_SAFE_INTEGER-2},done]);
  check(edge[1].epochNominalCoordinate===Number.MAX_SAFE_INTEGER,"exact limit");
  return {status:"PASS",...counts,newCpuExecutions:0,observedClt:null,physicalClt:null};
}
console.log(JSON.stringify(verify()));

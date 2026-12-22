// Pure synthetic nominal tick delivery. No CPU, actual device, MMIO or hardware.
// Explicit epoch-local phase zero is a test configuration, not a silicon reset rule.
function delivery(records, sinks) {
  const safe=n=>Number.isSafeInteger(n)&&n>=0;
  if(!Array.isArray(records)||!Array.isArray(sinks)||sinks.length<1||sinks.length>4)
    throw new RangeError("input");
  const ids=new Set();
  for(const s of sinks){
    if(!s||typeof s.id!=="string"||!s.id||ids.has(s.id)||
       !safe(s.period)||s.period===0||!safe(s.phase)||s.phase>=s.period)
      throw new RangeError("sink");
    ids.add(s.id);
  }
  const seen=new Set(), rows=[], events=[];
  let epoch=null,anchor=null,known=0,unknown=0,counters={};
  for(const r of records){
    if(!r||typeof r!=="object")throw new RangeError("record");
    if(r.kind==="begin"){
      if(typeof r.epoch!=="string"||!r.epoch||seen.has(r.epoch)||
         !(r.anchor===null||safe(r.anchor)))throw new RangeError("begin");
      seen.add(r.epoch);epoch=r.epoch;anchor=r.anchor;known=unknown=0;
      counters=Object.fromEntries(sinks.map(s=>[s.id,0]));
    }else{
      if(epoch===null||r.epoch!==epoch)throw new RangeError("epoch membership");
      if(r.kind==="unknown"){
        if(r.delta!==null)throw new RangeError("unknown delta");
        unknown++;
      }else if(r.kind==="advance"){
        const d=r.delta;
        if(!safe(d)||d>Number.MAX_SAFE_INTEGER-(anchor??0)-known)
          throw new RangeError("delta");
        // Explicitly bounded test fixture; never generate unbounded event arrays.
        if(d>64)throw new RangeError("fixture span");
        const end=known+d;
        if(anchor!==null&&unknown===0){
          const pending=[];
          for(const s of sinks){
            // First edge strictly after start; phase is relative to supplied epoch origin.
            const first=s.period-Number((BigInt(known)+BigInt(s.phase))%BigInt(s.period));
            for(let offset=first;offset<=d;offset+=s.period)
              pending.push({epoch,sink:s.id,localTick:known+offset,
                nominalCoordinate:anchor+known+offset});
          }
          pending.sort((a,b)=>a.localTick-b.localTick||(a.sink<b.sink?-1:a.sink>b.sink?1:0));
          for(const event of pending){
            event.sequence=++counters[event.sink];
            event.observedClt=null;event.physicalClt=null;
            events.push(event);
          }
        }
        known=end;
      }else throw new RangeError("kind");
    }
    rows.push({epoch,kind:r.kind,knownSubtotal:known,unknownCount:unknown,
      nominalCoordinate:anchor===null||unknown?null:anchor+known,
      deliveryEnabled:anchor!==null&&unknown===0,
      counters:{...counters},eventCount:events.length});
  }
  return {rows,events};
}
function verify(){
  const counts={histories:0,prefixChecks:0,eventsCompared:0,assertions:0,
    partitions:0,unknownPrefixes:0,unanchoredPrefixes:0,rejections:0};
  const check=(ok,label)=>{if(!ok)throw Error(label);counts.assertions++};
  const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const B=(epoch,anchor)=>({kind:"begin",epoch,anchor});
  const A=(epoch,delta)=>({kind:"advance",epoch,delta});
  const U=epoch=>({kind:"unknown",epoch,delta:null});
  // Independent per-tick enumerator, with BigInt arithmetic.
  function oracle(records,sinks){
    let epoch,anchor,known=0n,unknown=0,counters={},events=[],rows=[];
    for(const r of records){
      if(r.kind==="begin"){
        epoch=r.epoch;anchor=r.anchor===null?null:BigInt(r.anchor);
        known=0n;unknown=0;counters=Object.fromEntries(sinks.map(s=>[s.id,0]));
      }else if(r.kind==="unknown")unknown++;
      else{
        const end=known+BigInt(r.delta);
        if(anchor!==null&&!unknown){
          for(let tick=known+1n;tick<=end;tick++){
            for(const s of [...sinks].sort((a,b)=>a.id<b.id?-1:a.id>b.id?1:0)){
              if((tick+BigInt(s.phase))%BigInt(s.period)===0n)
                events.push({epoch,sink:s.id,localTick:Number(tick),
                  nominalCoordinate:Number(anchor+tick),sequence:++counters[s.id],
                  observedClt:null,physicalClt:null});
            }
          }
        }
        known=end;
      }
      rows.push({epoch,kind:r.kind,knownSubtotal:Number(known),unknownCount:unknown,
        nominalCoordinate:anchor===null||unknown?null:Number(anchor+known),
        deliveryEnabled:anchor!==null&&!unknown,counters:{...counters},eventCount:events.length});
    }
    return {rows,events};
  }
  function test(records,sinks){
    const before=JSON.stringify([records,sinks]),got=delivery(records,sinks),want=oracle(records,sinks);
    counts.histories++;check(JSON.stringify([records,sinks])===before,"input mutated");
    check(got.rows.length===want.rows.length,"rows");check(got.events.length===want.events.length,"events");
    for(let i=0;i<got.rows.length;i++){
      const row=got.rows[i], w=want.rows[i];
      counts.prefixChecks++;check(eq(row,w),"prefix");
      if(row.unknownCount)counts.unknownPrefixes++;
      if(!row.unknownCount&&row.nominalCoordinate===null)counts.unanchoredPrefixes++;
      if(!row.deliveryEnabled&&i>0&&records[i].kind!=="begin")
        check(row.eventCount===got.rows[i-1].eventCount,"unknown delivery");
    }
    const unique=new Set();
    for(let i=0;i<got.events.length;i++){
      const e=got.events[i],key=JSON.stringify([e.epoch,e.sink,e.sequence]);
      counts.eventsCompared++;check(eq(e,want.events[i]),"event");
      check(!unique.has(key),"duplicate");unique.add(key);
    }
    return got;
  }
  const configs=[
    [{id:"A",period:1,phase:0}],
    [{id:"B",period:3,phase:0},{id:"A",period:2,phase:0}],
    [{id:"C",period:5,phase:2},{id:"B",period:3,phase:1},{id:"A",period:2,phase:0}]
  ];
  for(const sinks of configs)for(const anchor of [0,17,Number.MAX_SAFE_INTEGER-32]){
    for(let total=0;total<=16;total++){
      const expected=oracle([B("E",anchor),A("E",total)],sinks);
      for(let x=0;x<=total;x++)for(let y=x;y<=total;y++){
        const actual=test([B("E",anchor),A("E",x),A("E",y-x),A("E",total-y),A("E",0)],sinks);
        counts.partitions++;check(eq(actual.events,expected.events),"partition events");
        const a=actual.rows.at(-1),b=expected.rows.at(-1);
        check(eq(a,b),"partition state");
      }
    }
  }
  for(const sinks of configs)for(const anchor of [null,0,17]){
    const alphabet=[A("E",0),A("E",1),A("E",3),U("E")];
    function walk(seq){
      test([B("E",anchor),...seq],sinks);
      for(const nextAnchor of [null,0,17])
        test([B("E",anchor),...seq,B("F",nextAnchor),A("F",3),A("F",0)],sinks);
      if(seq.length<3)for(const r of alphabet)walk([...seq,r]);
    }
    walk([]);
  }
  const s=configs[0],b=B("E",0);
  const invalid=[
    [null,s],[[],[]],[[],[{id:"A",period:0,phase:0}]],
    [[],[{id:"A",period:2,phase:2}]],
    [[],[s[0],s[0]]],[[A("E",1)],s],[[b,b],s],
    [[b,A("F",1)],s],[[b,A("E",-1)],s],[[b,A("E",true)],s],
    [[b,A("E",1.5)],s],[[b,A("E",65)],s],
    [[b,{kind:"unknown",epoch:"E",delta:0}],s],
    [[B("E",-1)],s],[[B("E",true)],s],
    [[B("E",Number.MAX_SAFE_INTEGER),A("E",1)],s],
    [[b,B("F",null),A("E",1)],s],
    [[b,{kind:"reanchor",epoch:"E",anchor:2}],s]
  ];
  for(const [records,sinks] of invalid){
    let rejected=false;try{delivery(records,sinks)}catch(e){rejected=e instanceof RangeError}
    check(rejected,"invalid accepted");counts.rejections++;
  }
  test([B("E",Number.MAX_SAFE_INTEGER-1),A("E",1),A("E",0)],s);
  const huge=[{id:"large",period:Number.MAX_SAFE_INTEGER,phase:Number.MAX_SAFE_INTEGER-2}];
  const exact=test([B("E",0),A("E",3),A("E",4)],huge);
  check(exact.events.length===1&&exact.events[0].localTick===2,"large phase exact");
  return {status:"PASS",...counts,newCpuExecutions:0,actualDeviceExecutions:0,observedClt:null,physicalClt:null};
}
console.log(JSON.stringify(verify()));

// In-memory synthetic event consumer, not an actual peripheral or durable queue.
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const safe=n=>Number.isSafeInteger(n)&&n>=0;
const fields=["epoch","sink","localTick","nominalCoordinate","sequence","observedClt","physicalClt"];
const validId=s=>typeof s==="string"&&s.length>0;
const identity=e=>JSON.stringify([e.epoch,e.sink,e.sequence]);
function validate(e){
  if(!e||Object.keys(e).length!==fields.length||!fields.every(k=>Object.hasOwn(e,k))||
     !validId(e.epoch)||!validId(e.sink)||!safe(e.localTick)||e.localTick===0||
     !safe(e.nominalCoordinate)||e.nominalCoordinate<e.localTick||!safe(e.sequence)||!e.sequence||
     e.observedClt!==null||e.physicalClt!==null)throw new RangeError("event");
  return Object.fromEntries(fields.map(k=>[k,e[k]]));
}
class Consumer {
  constructor(sinks){
    if(!Array.isArray(sinks)||!sinks.length||sinks.some(s=>!validId(s))||
       new Set(sinks).size!==sinks.length)throw new RangeError("sinks");
    this.sinks=[...sinks].sort();this.epoch=null;this.anchor=null;this.seen=new Set();
    this.entries=new Map();this.state=new Map();this.last=null;
  }
  begin(epoch,anchor){
    if(!validId(epoch)||this.seen.has(epoch)||!(anchor===null||safe(anchor))||
       [...this.entries.values()].some(x=>!x.acked))throw new RangeError("begin");
    this.seen.add(epoch);this.epoch=epoch;this.anchor=anchor;this.entries=new Map();
    this.state=new Map(this.sinks.map(s=>[s,0]));this.last=null;
  }
  apply(raw){
    const e=validate(raw),key=identity(e);
    if(this.epoch===null||e.epoch!==this.epoch||this.anchor===null||
       !this.state.has(e.sink)||e.nominalCoordinate-e.localTick!==this.anchor)
      throw new RangeError("epoch or sink");
    const prior=this.entries.get(key);
    if(prior){
      if(!eq(prior.event,e))throw new RangeError("conflicting duplicate");
      return prior.acked?"duplicate_acked":"duplicate_pending";
    }
    if(e.sequence!==this.state.get(e.sink)+1||
       (this.last&&(e.localTick<this.last.localTick||
       (e.localTick===this.last.localTick&&e.sink<=this.last.sink))))
      throw new RangeError("order or gap");
    this.entries.set(key,{event:e,acked:false});this.state.set(e.sink,e.sequence);
    this.last=e;return "applied";
  }
  ack(raw){
    const e=validate(raw);
    if(e.epoch!==this.epoch)throw new RangeError("epoch");
    const prior=this.entries.get(identity(e));
    if(!prior||!eq(prior.event,e))throw new RangeError("not applied or conflict");
    if(prior.acked)return "duplicate_ack";
    prior.acked=true;return "acked";
  }
  snapshot(){
    return {epoch:this.epoch,anchor:this.anchor,state:Object.fromEntries(this.state),
      entries:[...this.entries.values()].map(x=>({event:{...x.event},acked:x.acked})),
      pending:[...this.entries.values()].filter(x=>!x.acked).length,
      seen:[...this.seen],last:this.last?{...this.last}:null};
  }
}
function verify(fixtures){
 const counts={producerFixtures:fixtures.length,histories:0,observations:0,assertions:0,
   newApplications:0,newAcknowledgements:0,duplicateApplications:0,duplicateAcknowledgements:0,
   rejectionControls:0,epochTransitions:0};
 function check(x,label){if(!x)throw Error(label);counts.assertions++}
 function rejected(c,fn){const before=c.snapshot();let ok=false;
   try{fn()}catch(e){ok=e instanceof RangeError}
   check(ok,"expected rejection");check(eq(before,c.snapshot()),"rejection changed state");counts.rejectionControls++}
 for(const fixture of fixtures){
   const sinks=fixture.config.map(x=>x.id).sort(),anchor=fixture.records[0].anchor;
   const events=fixture.events.filter(e=>e.epoch==="E"),next=fixture.events.filter(e=>e.epoch==="G");
   // Independent direct enumeration of fixture schedule before the unknown interval.
   const expected=[];
   for(const [epoch,limit] of [["E",4],["G",2]]){
     const seq=Object.fromEntries(sinks.map(s=>[s,0]));
     for(let t=1;t<=limit;t++)for(const s of sinks){
       const cfg=fixture.config.find(x=>x.id===s);
       if((t+cfg.phase)%cfg.period===0)expected.push({epoch,sink:s,localTick:t,
         nominalCoordinate:anchor+t,sequence:++seq[s],observedClt:null,physicalClt:null});
     }
   }
   check(eq(fixture.events,expected),"producer fixture mismatch");
   // Enumerate every ordered first-application / arbitrary ack interleaving.
   // Duplicate attempts are tested at each prefix without branching identical states.
   function walk(actions,applied,acked){
     const c=new Consumer(sinks);c.begin("E",anchor);
     for(const [kind,i] of actions){
       const result=kind==="apply"?c.apply(events[i]):c.ack(events[i]);
       check(result===(kind==="apply"?"applied":"acked"),"replay operation");
     }
     counts.histories++;counts.observations++;
     const expectedState=Object.fromEntries(sinks.map(s=>[s,events.slice(0,applied).filter(e=>e.sink===s).length]));
     const want={epoch:"E",anchor,state:expectedState,
       entries:events.slice(0,applied).map((e,i)=>({event:e,acked:acked.includes(i)})),
       pending:applied-acked.length,seen:["E"],last:applied?events[applied-1]:null};
     check(eq(c.snapshot(),want),"independent prefix state");
     for(let i=0;i<applied;i++){
       const before=c.snapshot();
       check(c.apply(events[i])===(acked.includes(i)?"duplicate_acked":"duplicate_pending"),"duplicate apply");
       check(eq(before,c.snapshot()),"duplicate mutation");counts.duplicateApplications++;
       if(acked.includes(i)){check(c.ack(events[i])==="duplicate_ack","duplicate ack");
         check(eq(before,c.snapshot()),"duplicate ack mutation");counts.duplicateAcknowledgements++}
       rejected(c,()=>c.apply({...events[i],localTick:events[i].localTick+1,nominalCoordinate:events[i].nominalCoordinate+1}));
     }
     for(let i=applied;i<events.length;i++)rejected(c,()=>c.ack(events[i]));
     // Only unambiguously invalid future sequence gaps are rejected. A different
     // sink's unseen event can be accepted by a generic consumer lacking a full schedule.
     const e=events[0];
     rejected(c,()=>c.apply({...e,sequence:expectedState[e.sink]+2}));
     rejected(c,()=>c.apply({...e,epoch:"stale"}));
     rejected(c,()=>c.apply({...e,nominalCoordinate:null}));
     rejected(c,()=>c.apply({...e,observedClt:0}));
     rejected(c,()=>c.begin("E",anchor));
     if(applied!==acked.length)rejected(c,()=>c.begin("F",null));
     if(applied===events.length&&acked.length===applied){
       c.begin("F",null);counts.epochTransitions++;
       rejected(c,()=>c.apply({...e,epoch:"F"}));
       c.begin("G",anchor);counts.epochTransitions++;
       rejected(c,()=>c.ack(e));rejected(c,()=>c.apply(e));
       for(const n of next){check(c.apply(n)==="applied","new epoch apply");check(c.ack(n)==="acked","new epoch ack")}
       check(c.snapshot().pending===0&&c.snapshot().entries.length===next.length,"new epoch state");
       check(eq(c.snapshot().state,Object.fromEntries(sinks.map(s=>[s,next.filter(e=>e.sink===s).length]))),"new epoch counter");
     }
     if(applied<events.length){counts.newApplications++;walk([...actions,["apply",applied]],applied+1,acked)}
     for(let i=0;i<applied;i++)if(!acked.includes(i)){counts.newAcknowledgements++;walk([...actions,["ack",i]],applied,[...acked,i])}
   }
   walk([],0,[]);
 }
 // Directed boundaries independent of the ordered fixture traversal.
 const c=new Consumer(["A","B"]);c.begin("T",17);
 const a={epoch:"T",sink:"A",localTick:2,nominalCoordinate:19,sequence:1,observedClt:null,physicalClt:null};
 const b={...a,sink:"B"};
 check(c.apply(b)==="applied","directed first application");
 rejected(c,()=>c.apply(a)); // same tick, earlier sink would violate ordered input
 rejected(c,()=>c.apply({...a,localTick:1,nominalCoordinate:18}));
 rejected(c,()=>c.apply({...a,localTick:3,nominalCoordinate:21})); // wrong anchor
 rejected(c,()=>c.apply({...b,sink:"unknown",localTick:3,nominalCoordinate:20}));
 rejected(c,()=>c.ack({...b,localTick:3,nominalCoordinate:20}));
 const raw={...a,localTick:3,nominalCoordinate:20};
 const immutable={...raw};check(c.apply(raw)==="applied","directed later application");
 raw.localTick=99;raw.nominalCoordinate=116;
 const copy=c.snapshot();copy.entries[1].event.localTick=999;copy.last.localTick=999;
 check(c.ack(immutable)==="acked","input and snapshot isolation");
 check(c.snapshot().entries[1].event.localTick===3&&c.snapshot().last.localTick===3,"stored event immutable from copies");
 check(c.ack(b)==="acked","directed final acknowledgement");
 check(c.snapshot().pending===0,"directed no pending");
 counts.directedBoundaryCases=1;
 return {status:"PASS",...counts,newCpuExecutions:0,actualDeviceExecutions:0,observedClt:null,physicalClt:null};
}

const fixtures=[
  {
    "records": [
      {
        "kind": "begin",
        "epoch": "E",
        "anchor": 0
      },
      {
        "kind": "advance",
        "epoch": "E",
        "delta": 4
      },
      {
        "kind": "unknown",
        "epoch": "E",
        "delta": null
      },
      {
        "kind": "advance",
        "epoch": "E",
        "delta": 4
      },
      {
        "kind": "begin",
        "epoch": "F",
        "anchor": null
      },
      {
        "kind": "advance",
        "epoch": "F",
        "delta": 4
      },
      {
        "kind": "begin",
        "epoch": "G",
        "anchor": 0
      },
      {
        "kind": "advance",
        "epoch": "G",
        "delta": 2
      }
    ],
    "config": [
      {
        "id": "B",
        "period": 3,
        "phase": 0
      },
      {
        "id": "A",
        "period": 2,
        "phase": 0
      }
    ],
    "events": [
      {
        "epoch": "E",
        "sink": "A",
        "localTick": 2,
        "nominalCoordinate": 2,
        "sequence": 1,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "E",
        "sink": "B",
        "localTick": 3,
        "nominalCoordinate": 3,
        "sequence": 1,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "E",
        "sink": "A",
        "localTick": 4,
        "nominalCoordinate": 4,
        "sequence": 2,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "G",
        "sink": "A",
        "localTick": 2,
        "nominalCoordinate": 2,
        "sequence": 1,
        "observedClt": null,
        "physicalClt": null
      }
    ]
  },
  {
    "records": [
      {
        "kind": "begin",
        "epoch": "E",
        "anchor": 0
      },
      {
        "kind": "advance",
        "epoch": "E",
        "delta": 4
      },
      {
        "kind": "unknown",
        "epoch": "E",
        "delta": null
      },
      {
        "kind": "advance",
        "epoch": "E",
        "delta": 4
      },
      {
        "kind": "begin",
        "epoch": "F",
        "anchor": null
      },
      {
        "kind": "advance",
        "epoch": "F",
        "delta": 4
      },
      {
        "kind": "begin",
        "epoch": "G",
        "anchor": 0
      },
      {
        "kind": "advance",
        "epoch": "G",
        "delta": 2
      }
    ],
    "config": [
      {
        "id": "B",
        "period": 2,
        "phase": 1
      },
      {
        "id": "A",
        "period": 2,
        "phase": 0
      }
    ],
    "events": [
      {
        "epoch": "E",
        "sink": "B",
        "localTick": 1,
        "nominalCoordinate": 1,
        "sequence": 1,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "E",
        "sink": "A",
        "localTick": 2,
        "nominalCoordinate": 2,
        "sequence": 1,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "E",
        "sink": "B",
        "localTick": 3,
        "nominalCoordinate": 3,
        "sequence": 2,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "E",
        "sink": "A",
        "localTick": 4,
        "nominalCoordinate": 4,
        "sequence": 2,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "G",
        "sink": "B",
        "localTick": 1,
        "nominalCoordinate": 1,
        "sequence": 1,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "G",
        "sink": "A",
        "localTick": 2,
        "nominalCoordinate": 2,
        "sequence": 1,
        "observedClt": null,
        "physicalClt": null
      }
    ]
  },
  {
    "records": [
      {
        "kind": "begin",
        "epoch": "E",
        "anchor": 17
      },
      {
        "kind": "advance",
        "epoch": "E",
        "delta": 4
      },
      {
        "kind": "unknown",
        "epoch": "E",
        "delta": null
      },
      {
        "kind": "advance",
        "epoch": "E",
        "delta": 4
      },
      {
        "kind": "begin",
        "epoch": "F",
        "anchor": null
      },
      {
        "kind": "advance",
        "epoch": "F",
        "delta": 4
      },
      {
        "kind": "begin",
        "epoch": "G",
        "anchor": 17
      },
      {
        "kind": "advance",
        "epoch": "G",
        "delta": 2
      }
    ],
    "config": [
      {
        "id": "B",
        "period": 3,
        "phase": 0
      },
      {
        "id": "A",
        "period": 2,
        "phase": 0
      }
    ],
    "events": [
      {
        "epoch": "E",
        "sink": "A",
        "localTick": 2,
        "nominalCoordinate": 19,
        "sequence": 1,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "E",
        "sink": "B",
        "localTick": 3,
        "nominalCoordinate": 20,
        "sequence": 1,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "E",
        "sink": "A",
        "localTick": 4,
        "nominalCoordinate": 21,
        "sequence": 2,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "G",
        "sink": "A",
        "localTick": 2,
        "nominalCoordinate": 19,
        "sequence": 1,
        "observedClt": null,
        "physicalClt": null
      }
    ]
  },
  {
    "records": [
      {
        "kind": "begin",
        "epoch": "E",
        "anchor": 17
      },
      {
        "kind": "advance",
        "epoch": "E",
        "delta": 4
      },
      {
        "kind": "unknown",
        "epoch": "E",
        "delta": null
      },
      {
        "kind": "advance",
        "epoch": "E",
        "delta": 4
      },
      {
        "kind": "begin",
        "epoch": "F",
        "anchor": null
      },
      {
        "kind": "advance",
        "epoch": "F",
        "delta": 4
      },
      {
        "kind": "begin",
        "epoch": "G",
        "anchor": 17
      },
      {
        "kind": "advance",
        "epoch": "G",
        "delta": 2
      }
    ],
    "config": [
      {
        "id": "B",
        "period": 2,
        "phase": 1
      },
      {
        "id": "A",
        "period": 2,
        "phase": 0
      }
    ],
    "events": [
      {
        "epoch": "E",
        "sink": "B",
        "localTick": 1,
        "nominalCoordinate": 18,
        "sequence": 1,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "E",
        "sink": "A",
        "localTick": 2,
        "nominalCoordinate": 19,
        "sequence": 1,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "E",
        "sink": "B",
        "localTick": 3,
        "nominalCoordinate": 20,
        "sequence": 2,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "E",
        "sink": "A",
        "localTick": 4,
        "nominalCoordinate": 21,
        "sequence": 2,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "G",
        "sink": "B",
        "localTick": 1,
        "nominalCoordinate": 18,
        "sequence": 1,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "G",
        "sink": "A",
        "localTick": 2,
        "nominalCoordinate": 19,
        "sequence": 1,
        "observedClt": null,
        "physicalClt": null
      }
    ]
  },
  {
    "records": [
      {
        "kind": "begin",
        "epoch": "E",
        "anchor": 9007199254740975
      },
      {
        "kind": "advance",
        "epoch": "E",
        "delta": 4
      },
      {
        "kind": "unknown",
        "epoch": "E",
        "delta": null
      },
      {
        "kind": "advance",
        "epoch": "E",
        "delta": 4
      },
      {
        "kind": "begin",
        "epoch": "F",
        "anchor": null
      },
      {
        "kind": "advance",
        "epoch": "F",
        "delta": 4
      },
      {
        "kind": "begin",
        "epoch": "G",
        "anchor": 9007199254740975
      },
      {
        "kind": "advance",
        "epoch": "G",
        "delta": 2
      }
    ],
    "config": [
      {
        "id": "B",
        "period": 3,
        "phase": 0
      },
      {
        "id": "A",
        "period": 2,
        "phase": 0
      }
    ],
    "events": [
      {
        "epoch": "E",
        "sink": "A",
        "localTick": 2,
        "nominalCoordinate": 9007199254740977,
        "sequence": 1,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "E",
        "sink": "B",
        "localTick": 3,
        "nominalCoordinate": 9007199254740978,
        "sequence": 1,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "E",
        "sink": "A",
        "localTick": 4,
        "nominalCoordinate": 9007199254740979,
        "sequence": 2,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "G",
        "sink": "A",
        "localTick": 2,
        "nominalCoordinate": 9007199254740977,
        "sequence": 1,
        "observedClt": null,
        "physicalClt": null
      }
    ]
  },
  {
    "records": [
      {
        "kind": "begin",
        "epoch": "E",
        "anchor": 9007199254740975
      },
      {
        "kind": "advance",
        "epoch": "E",
        "delta": 4
      },
      {
        "kind": "unknown",
        "epoch": "E",
        "delta": null
      },
      {
        "kind": "advance",
        "epoch": "E",
        "delta": 4
      },
      {
        "kind": "begin",
        "epoch": "F",
        "anchor": null
      },
      {
        "kind": "advance",
        "epoch": "F",
        "delta": 4
      },
      {
        "kind": "begin",
        "epoch": "G",
        "anchor": 9007199254740975
      },
      {
        "kind": "advance",
        "epoch": "G",
        "delta": 2
      }
    ],
    "config": [
      {
        "id": "B",
        "period": 2,
        "phase": 1
      },
      {
        "id": "A",
        "period": 2,
        "phase": 0
      }
    ],
    "events": [
      {
        "epoch": "E",
        "sink": "B",
        "localTick": 1,
        "nominalCoordinate": 9007199254740976,
        "sequence": 1,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "E",
        "sink": "A",
        "localTick": 2,
        "nominalCoordinate": 9007199254740977,
        "sequence": 1,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "E",
        "sink": "B",
        "localTick": 3,
        "nominalCoordinate": 9007199254740978,
        "sequence": 2,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "E",
        "sink": "A",
        "localTick": 4,
        "nominalCoordinate": 9007199254740979,
        "sequence": 2,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "G",
        "sink": "B",
        "localTick": 1,
        "nominalCoordinate": 9007199254740976,
        "sequence": 1,
        "observedClt": null,
        "physicalClt": null
      },
      {
        "epoch": "G",
        "sink": "A",
        "localTick": 2,
        "nominalCoordinate": 9007199254740977,
        "sequence": 1,
        "observedClt": null,
        "physicalClt": null
      }
    ]
  }
];
console.log(JSON.stringify(verify(fixtures)));

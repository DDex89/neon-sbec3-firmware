// Offline synthetic schedule completeness, not a production peripheral scheduler.
function qualify(producer,Consumer,fixtures){
 const counts={fixtures:0,epochs:0,subsets:0,ackSubsets:0,assertions:0,completeKnownPrefixes:0,
   missingEvents:0,pendingAcks:0,unknownEpochs:0,unanchoredEpochs:0,rejections:0};
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const need=(x,k)=>{if(!x)throw Error(k);counts.assertions++};
 // Domain must be supplied by the producer, never inferred from consumer counters.
 function assess(expected,snapshot,coverage){
   const actual=snapshot.entries.map(x=>x.event);
   if(actual.some((e,i)=>!eq(e,expected[i])))return "domain_mismatch";
   if(actual.length!==expected.length)return "missing_events";
   if(snapshot.entries.some(x=>!x.acked))return "pending_ack";
   return coverage==="known"?"complete_known":"complete_generated_prefix_only";
 }
 for(const f of fixtures){
   const out=producer(f.records,f.config);
   need(eq(out.events,f.events),"pinned fixture event equality");counts.fixtures++;
   for(const epoch of ["E","F","G"]){
     const begin=f.records.find(r=>r.kind==="begin"&&r.epoch===epoch);
     const rows=out.rows.filter(r=>r.epoch===epoch),end=rows.at(-1);
     const coverage=begin.anchor===null?"unanchored":end.unknownCount?"unknown":"known";
     const expected=out.events.filter(e=>e.epoch===epoch),n=expected.length;
     counts.epochs++;if(coverage==="unknown")counts.unknownEpochs++;
     if(coverage==="unanchored")counts.unanchoredEpochs++;
     for(let mask=0;mask<(1<<n);mask++){
       const selected=expected.filter((_,i)=>mask&(1<<i));counts.subsets++;
       for(let am=0;am<(1<<selected.length);am++){
         const con=new Consumer(f.config.map(s=>s.id));con.begin(epoch,begin.anchor);
         let rejected=false;
         for(const e of selected){try{con.apply(e)}catch(err){if(!(err instanceof RangeError))throw err;rejected=true;break}}
         if(rejected){counts.rejections++;continue}
         selected.forEach((e,i)=>{if(am&(1<<i))con.ack(e)});
         const snap=con.snapshot(),before=JSON.stringify(snap),got=assess(expected,snap,coverage);
         counts.ackSubsets++;
         // Independent set-based completeness and order oracle.
         const full=selected.length===n,allAck=am===(1<<selected.length)-1;
         const prefix=selected.every((e,i)=>eq(e,expected[i]));
         const want=!prefix?"domain_mismatch":!full?"missing_events":!allAck?"pending_ack":
           coverage==="known"?"complete_known":"complete_generated_prefix_only";
         need(got===want,"closure classification");need(JSON.stringify(con.snapshot())===before,"read only");
         if(!full){counts.missingEvents++;need(!got.startsWith("complete"),"missing cannot close")}
         if(full&&!allAck){counts.pendingAcks++;need(got==="pending_ack","pending cannot close")}
         if(full&&allAck){counts.completeKnownPrefixes++;need(got.startsWith("complete"),"full generated domain");if(coverage!=="known")need(got==="complete_generated_prefix_only","unknown not full time")}
       }
     }
   }
 }
 return {status:"PASS",...counts,newCpuExecutions:0,actualDeviceExecutions:0,observedClt:null,physicalClt:null};
}

export {qualify};

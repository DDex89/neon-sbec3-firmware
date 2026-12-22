// Isolated synthetic transition gate. A supplied complete fixture is not a live schedule.
function qualify(producer,Consumer,fixtures){
 const copy=x=>JSON.parse(JSON.stringify(x)),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const counts={fixtures:0,epochs:0,attemptedCases:0,acceptedCases:0,applicationRejections:0,
   transitionRejections:0,missingRejections:0,pendingRejections:0,domainRejections:0,
   partialPolicyRejections:0,knownClosures:0,prefixOnlyClosures:0,staleRejections:0,
   invalidPolicyRejections:0,assertions:0};
 const need=(x,k)=>{if(!x)throw Error(k);counts.assertions++};
 class Gate{
   #consumer; #plan; #index=0; #closed=[];
   constructor(sinks,plan){
     this.#plan=copy(plan);this.#consumer=new Consumer(sinks);
     this.#consumer.begin(this.#plan[0].epoch,this.#plan[0].anchor);
   }
   apply(e){return this.#consumer.apply(e)}
   ack(e){return this.#consumer.ack(e)}
   snapshot(){return {index:this.#index,closed:copy(this.#closed),consumer:this.#consumer.snapshot()}}
   advance(policy){
     if(policy!=="known_only"&&policy!=="allow_generated_prefix")throw new RangeError("invalid_policy");
     const plan=this.#plan[this.#index],snap=this.#consumer.snapshot(),actual=snap.entries;
     if(this.#index+1>=this.#plan.length)throw new RangeError("no_successor");
     if(actual.some((x,i)=>!eq(x.event,plan.events[i])))throw new RangeError("domain_mismatch");
     if(actual.length!==plan.events.length)throw new RangeError("missing_events");
     if(actual.some(x=>!x.acked))throw new RangeError("pending_ack");
     if(plan.coverage!=="known"&&policy!=="allow_generated_prefix")throw new RangeError("partial_policy");
     const receipt={epoch:plan.epoch,classification:plan.coverage==="known"?"complete_known":"complete_generated_prefix_only",
       expected:plan.events.length,acknowledged:actual.length,coverage:plan.coverage,
       observedClt:null,physicalClt:null};
     const next=this.#plan[this.#index+1];
     this.#consumer.begin(next.epoch,next.anchor);
     this.#closed.push(receipt);this.#index++;
     return copy(receipt);
   }
 }
 function rejected(g,fn,reason){
   const before=g.snapshot();let caught=null;
   try{fn()}catch(e){if(!(e instanceof RangeError))throw e;caught=e.message}
   need(caught===reason,"rejection "+reason+" vs "+caught);
   need(eq(before,g.snapshot()),"rejection changed state");
 }
 for(const f of fixtures){
   const out=producer(f.records,f.config);need(eq(out.events,f.events),"pinned producer fixtures");counts.fixtures++;
   const plan=f.records.filter(r=>r.kind==="begin").map(b=>{
     const last=out.rows.filter(r=>r.epoch===b.epoch).at(-1);
     return {epoch:b.epoch,anchor:b.anchor,coverage:b.anchor===null?"unanchored":last.unknownCount?"unknown":"known",
       events:out.events.filter(e=>e.epoch===b.epoch)};
   });
   // A terminal unanchored sentinel provides an explicit successor for every tested epoch.
   plan.push({epoch:"END",anchor:null,coverage:"unanchored",events:[]});
   for(let index=0;index<plan.length-1;index++){
     const current=plan[index],expected=current.events,n=expected.length;counts.epochs++;
     for(let mask=0;mask<(1<<n);mask++){
       const selected=expected.filter((_,i)=>mask&(1<<i));
       for(let am=0;am<(1<<selected.length);am++){
         counts.attemptedCases++;
         const g=new Gate(f.config.map(s=>s.id),plan.slice(index));
         let failed=false;
         for(const e of selected){try{g.apply(e)}catch(err){if(!(err instanceof RangeError))throw err;failed=true;break}}
         if(failed){counts.applicationRejections++;continue}
         counts.acceptedCases++;
         selected.forEach((e,i)=>{if(am&(1<<i))g.ack(e)});
         rejected(g,()=>g.advance("unknown_policy"),"invalid_policy");counts.invalidPolicyRejections++;
         const full=selected.length===n,ack=am===(1<<selected.length)-1,
           prefix=selected.every((e,i)=>eq(e,expected[i]));
         const reason=!prefix?"domain_mismatch":!full?"missing_events":!ack?"pending_ack":null;
         if(reason){
           for(const policy of ["known_only","allow_generated_prefix"]){
             rejected(g,()=>g.advance(policy),reason);counts.transitionRejections++;
             counts[reason==="domain_mismatch"?"domainRejections":reason==="missing_events"?"missingRejections":"pendingRejections"]++;
           }
           continue;
         }
         if(current.coverage!=="known"){
           rejected(g,()=>g.advance("known_only"),"partial_policy");
           counts.transitionRejections++;counts.partialPolicyRejections++;
         }
         const receipt=g.advance(current.coverage==="known"?"known_only":"allow_generated_prefix");
         need(receipt.classification===(current.coverage==="known"?"complete_known":"complete_generated_prefix_only"),"receipt");
         need(receipt.expected===n&&receipt.acknowledged===n,"receipt counts");
         need(receipt.observedClt===null&&receipt.physicalClt===null,"unmeasured");
         const snap=g.snapshot(),next=plan[index+1];
         need(snap.consumer.epoch===next.epoch&&snap.consumer.anchor===next.anchor,"successor");
         need(snap.consumer.pending===0&&snap.consumer.entries.length===0,"no carryover");
         need(snap.closed.length===1&&eq(snap.closed[0],receipt),"receipt retained");
         receipt.expected=999;need(g.snapshot().closed[0].expected===n,"receipt alias");
         if(current.coverage==="known")counts.knownClosures++;else counts.prefixOnlyClosures++;
         if(expected.length){
           rejected(g,()=>g.apply(expected[0]),"epoch or sink");counts.staleRejections++;
           rejected(g,()=>g.ack(expected[0]),"epoch");counts.staleRejections++;
         }
       }
     }
   }
   // Exercise a complete multi-epoch sequence in one instance, not isolated successors only.
   const g=new Gate(f.config.map(s=>s.id),plan);
   for(const epoch of plan.slice(0,-1)){
     for(const e of epoch.events){need(g.apply(e)==="applied","sequence apply");need(g.ack(e)==="acked","sequence ack")}
     g.advance(epoch.coverage==="known"?"known_only":"allow_generated_prefix");
   }
   need(g.snapshot().closed.length===3&&g.snapshot().consumer.epoch==="END","full sequence");
   rejected(g,()=>g.advance("allow_generated_prefix"),"no_successor");
 }
 return {status:"PASS",...counts,newCpuExecutions:0,actualDeviceExecutions:0,observedClt:null,physicalClt:null};
}

export {qualify};

// Run: node verify_reset_clock_seam.cjs binding.json native.json
function qualify(m,r){
 const n={assertions:0,mmioRows:0,resetCases:0,resetEvents:0,crossCases:0,assertionsOfReset:0,staleTokenDenials:0,unanchoredCommits:0,localAnchors:0,stepObservations:0,blockedOrIncompleteSupersessions:0};
 const ck=(v,k)=>{if(!v)throw Error(k);n.assertions++};
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 ck(m.status==="PASS"&&r.status==="PASS","status");
 ck(m.observedClt===null&&m.physicalClt===null&&r.nominalClt===null&&r.observedClt===null&&r.physicalClt===null,"timing scope");
 ck(m.fixedFormCredit===0&&m.newUniqueSemanticCoverage===0&&r.newISAForms===0,"credit");
 for(const [k,p] of Object.entries(r.corePins)){const q=m.inputs["core/"+k];ck(q.gitBlob===p[0]&&q.sha256===p[1],"core identity "+k);}
 const mmkeys=new Set(),rkeys=new Set(),tot={};
 for(const s of m.scenarios){const k=[s.cpu,s.mode,s.period,s.initial,s.denialControls].join("|");ck(!mmkeys.has(k),"duplicate MMIO");mmkeys.add(k);ck(s.coordinate===(s.mode==="normal"?s.knownSubtotal:null),"coordinate");ck(s.completed===s.outcomes.filter(x=>x==="completed").length,"retirement");ck(s.events===Math.floor(s.knownSubtotal/s.period),"events");n.mmioRows++;}
 for(const c of r.cases){const k=[c.cpu,c.mode,c.first,c.second,c.path].join("|");ck(!rkeys.has(k),"duplicate reset");rkeys.add(k);let prior=c.initial;
 for(const e of c.events){const a=prior.cycle,b=e.state.cycle;tot[e.event]=(tot[e.event]||0)+1;
 if(e.event==="reject")ck(eq(e.state,prior),"rejection state");
 if(e.event==="assert")ck(b.epoch===a.epoch+1&&b.revision===a.revision+1&&!b.committed&&b.reset.phase==="asserted","reset assertion");
 if(e.event==="commit")ck(b.epoch===a.epoch&&b.committed&&b.reset.phase==="ready","commit");
 if(e.event==="step")ck(b.committed&&b.reset.known===65535,"step gate");
 prior=e.state;n.resetEvents++;}n.resetCases++;}
 ck(mmkeys.size===96&&rkeys.size===48,"matrix sizes");for(const [k,v] of Object.entries(tot))ck(r.totals[k]===v,"event total "+k);
 // New synthetic accounting contract only. Recorded reset events are not reexecuted.
 // The old MMIO summary is sealed; no physical or absolute coordinate can be recovered.
 for(const s of m.scenarios)for(const c of r.cases.filter(c=>c.cpu===s.cpu))for(const policy of ["unanchored","explicit-local-zero"]){
  n.crossCases++;const archived=JSON.stringify(s);let state={epoch:0,token:0,local:s.coordinate,absolute:s.coordinate,ready:true,subtotal:s.knownSubtotal,events:s.events};let prior=c.initial;
  for(const e of c.events){const a=prior.cycle,b=e.state.cycle;
   if(e.event==="assert"){
    if(a.epoch>0&&!a.committed)n.blockedOrIncompleteSupersessions++;
    const oldToken=state.token;state={epoch:b.epoch,token:state.token+1,local:null,absolute:null,ready:false,subtotal:0,events:0};n.assertionsOfReset++;
    const accept=(token)=>token===state.token&&state.ready;
    ck(!accept(oldToken)&&!accept(state.token),"stale or premature admission");n.staleTokenDenials++;
   } else if(e.event==="commit"){
    ck(!state.ready&&state.epoch===b.epoch,"commit lifecycle");
    state.ready=b.reset.known===65535;state.local=state.ready&&policy==="explicit-local-zero"?0:null;
    if(state.local===0)n.localAnchors++;else n.unanchoredCommits++;
   } else if(e.event==="step"){
    ck(state.ready&&state.epoch===b.epoch,"recorded step admission");n.stepObservations++;
    // No duration assigned to recorded reset-fixture step in this accounting replay.
   } else if(e.event==="reject"){
    const snapshot=JSON.stringify(state);
    ck(eq(e.state,prior)&&JSON.stringify(state)===snapshot,"rejection replay");
   }
   if(b.epoch>0){ck(state.absolute===null&&state.events===0&&state.subtotal===0,"no reset time credit");ck(state.local===null||state.local===0,"local anchor");}
   ck(JSON.stringify(s)===archived,"old evidence immutable");prior=e.state;
  }
 }
 return {id:"CPU16-RESET-CLOCK-SEAM-REPLAY01-20261216",status:"UNIT_REPLAY_PASS",counts:n,resetEventTotals:tot,physicalClt:null,observedClt:null,newCPUExecutions:0,newUniqueSemanticCoverage:0,fixedFormCredit:0,scope:"Documentary replay of pinned MMIO summaries and reset histories, with two explicit synthetic coordinate policies. Not live CPU/MMIO/reset integration, not device persistence or measured timing."};
}
const fs=require('node:fs'), crypto=require('node:crypto');
const paths=process.argv.slice(2);if(paths.length!==2)throw Error('two input files required');
const pins=["aa99e0d8316d2feb2a5f7bd5c9cf0592e69b467d","4d5f8c16e6d39a65d675b82a3074c6a9f25b2537"];
const inputs=paths.map((p,i)=>{const b=fs.readFileSync(p);const h=crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');if(h!==pins[i])throw Error('input blob mismatch '+p);return JSON.parse(b);});
console.log(JSON.stringify(qualify(...inputs),null,2));

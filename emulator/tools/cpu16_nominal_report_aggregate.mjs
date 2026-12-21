// Offline aggregation of explicitly admitted report metadata. No test execution, no firmware access, no timing measurement.
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';
export function aggregateApprovedReports(referenceId,fixedIds,reports){
  const bad=(m)=>{throw new Error(m)};
  const id=x=>typeof x==="string"&&x.length>0&&x.trim()===x;
  const num=x=>Number.isSafeInteger(x)&&x>=0;
  const add=(a,b)=>{const s=a+b;if(!num(s))bad("unsafe aggregate");return s};
  if(!id(referenceId)||!Array.isArray(fixedIds)||!fixedIds.length||fixedIds.some(x=>!id(x)))bad("reference");
  const allowed=new Set(fixedIds);
  if(allowed.size!==fixedIds.length||!Array.isArray(reports))bad("input");
  const unique=new Map(), evidence=new Map(), covered=new Set();
  let completed=0,nominalClt=0,duplicateReports=0,formPlacements=0;
  for(const r of reports){
    if(!r||typeof r!=="object"||r.referenceId!==referenceId||!id(r.runId)||!id(r.evidenceId)||r.status!=="PASS"||r.exitCode!==0||r.observedClt!==null||!num(r.completed)||!num(r.nominalClt)||!Array.isArray(r.forms)||r.forms.length===0)bad("unadmitted or malformed report");
    if(r.forms.some(x=>!allowed.has(x))||new Set(r.forms).size!==r.forms.length||r.completed<r.forms.length||r.nominalClt<r.completed)bad("invalid fixed-form report");
    const forms=[...r.forms].sort();
    const signature=JSON.stringify([r.evidenceId,r.completed,r.nominalClt,forms]);
    if(unique.has(r.runId)){
      if(unique.get(r.runId)!==signature)bad("conflicting run identity");
      duplicateReports++;continue;
    }
    if(evidence.has(r.evidenceId))bad("evidence reused with different run identity");
    unique.set(r.runId,signature);evidence.set(r.evidenceId,r.runId);
    completed=add(completed,r.completed);nominalClt=add(nominalClt,r.nominalClt);formPlacements=add(formPlacements,forms.length);
    for(const f of forms)covered.add(f);
  }
  return {referenceId,distinctReports:unique.size,duplicateReports,coveredForms:[...covered].sort(),remainingForms:[...allowed].filter(x=>!covered.has(x)).sort(),fixedCount:allowed.size,coveredCount:covered.size,remainingCount:allowed.size-covered.size,overlappingFormPlacements:formPlacements-covered.size,completed,nominalClt,observedClt:null,physicalClt:null};
}
// External admission metadata is supplied by a caller who verified process and input identities.
export function normalizeCompletedHistogram(referenceId,referenceForms,raw,admission){
  const fail=message=>{throw new Error(message)};
  const hex=v=>typeof v==="string"&&/^[0-9a-f]{40}$/.test(v);
  const id=v=>typeof v==="string"&&v.length>0&&v.trim()===v;
  const positive=v=>Number.isSafeInteger(v)&&v>0;
  if(!hex(referenceId)||!referenceForms||typeof referenceForms!=="object"||
     !admission||admission.referenceId!==referenceId||!id(admission.runId)||
     !id(admission.evidenceId)||admission.exitCode!==0||
     !hex(admission.runnerBlob)||!hex(admission.collectorBlob))fail("missing verified admission metadata");
  if(!raw||raw.status!=="PASS"||raw.referenceBlob!==referenceId||
     raw.runnerBlob!==admission.runnerBlob||raw.collectorBlob!==admission.collectorBlob||
     raw.observedClt!==null||raw.physicalClt!==null||
     !positive(raw.forms)||!positive(raw.instructionSteps)||!positive(raw.nominalClt)||
     !Array.isArray(raw.completedByForm)||raw.completedByForm.length!==raw.forms)
    fail("incomplete or inconsistent successful report");
  const ids=new Set();let completed=0,nominalClt=0;
  for(const row of raw.completedByForm){
    if(!row||!id(row.formId)||ids.has(row.formId)||!Object.hasOwn(referenceForms,row.formId))fail("unknown or duplicate form");
    const f=referenceForms[row.formId];
    if(!f||f.kind!=="fixed"||!positive(f.fixed_clt)||!positive(row.completed)||
       !positive(row.nominalClt)||row.completed*f.fixed_clt!==row.nominalClt)fail("inconsistent fixed-reference count");
    ids.add(row.formId);completed+=row.completed;nominalClt+=row.nominalClt;
    if(!Number.isSafeInteger(completed)||!Number.isSafeInteger(nominalClt))fail("unsafe total");
  }
  if(completed!==raw.instructionSteps||nominalClt!==raw.nominalClt)fail("histogram total mismatch");
  return {runId:admission.runId,evidenceId:admission.evidenceId,referenceId,status:"PASS",exitCode:0,forms:[...ids].sort(),completed,nominalClt,observedClt:null};
}
export function completionImportSelfTest(){
  const referenceId="a".repeat(40), runnerBlob="b".repeat(40), collectorBlob="c".repeat(40);
  const ref={A:{kind:"fixed",fixed_clt:2},B:{kind:"fixed",fixed_clt:4},C:{kind:"fixed",fixed_clt:6},D:{kind:"conditional",fixed_clt:null}};
  const adm={referenceId,runnerBlob,collectorBlob,runId:"test",evidenceId:"fixture",exitCode:0};
  const make=counts=>{
    const rows=Object.entries(counts).filter(([,n])=>n>0).map(([formId,completed])=>({formId,completed,nominalClt:completed*ref[formId].fixed_clt}));
    return {status:"PASS",referenceBlob:referenceId,runnerBlob,collectorBlob,forms:rows.length,instructionSteps:rows.reduce((s,r)=>s+r.completed,0),nominalClt:rows.reduce((s,r)=>s+r.nominalClt,0),observedClt:null,physicalClt:null,completedByForm:rows};
  };
  let checks=0,scenarios=0,rejections=0;
  const eq=(a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error("completion import self-test");checks++};
  for(let a=0;a<5;a++)for(let b=0;b<5;b++)for(let c=0;c<5;c++){
    if(a+b+c===0)continue;
    const raw=make({A:a,B:b,C:c});const result=normalizeCompletedHistogram(referenceId,ref,raw,adm);
    eq(result.forms,["A","B","C"].filter((_,k)=>[a,b,c][k]>0));
    eq(result.completed,a+b+c);eq(result.nominalClt,2*a+4*b+6*c);
    eq(result.observedClt,null);eq(result.exitCode,0);scenarios++;
  }
  const raw=make({A:2,B:3});
  const controls=[
    [{...raw,status:"FAIL"},adm],[raw,{...adm,exitCode:1}],[raw,{...adm,exitCode:null}],
    [{...raw,referenceBlob:"d".repeat(40)},adm],[{...raw,runnerBlob:"d".repeat(40)},adm],
    [{...raw,collectorBlob:"d".repeat(40)},adm],[{...raw,observedClt:0},adm],[{...raw,physicalClt:0},adm],
    [{...raw,forms:1},adm],[{...raw,instructionSteps:6},adm],[{...raw,nominalClt:18},adm],
    [{...raw,completedByForm:[raw.completedByForm[0],raw.completedByForm[0]]},adm],
    [{...raw,completedByForm:[{...raw.completedByForm[0],formId:"D"},raw.completedByForm[1]]},adm],
    [{...raw,completedByForm:[{...raw.completedByForm[0],formId:"X"},raw.completedByForm[1]]},adm],
    [{...raw,completedByForm:[{...raw.completedByForm[0],completed:0},raw.completedByForm[1]]},adm],
    [{...raw,completedByForm:[{...raw.completedByForm[0],completed:1.5},raw.completedByForm[1]]},adm],
    [{...raw,completedByForm:[{...raw.completedByForm[0],nominalClt:5},raw.completedByForm[1]]},adm],
    [raw,{...adm,evidenceId:""}],[make({}),adm],
    [{...raw,completedByForm:[{...raw.completedByForm[0],completed:Number.MAX_SAFE_INTEGER,nominalClt:Number.MAX_SAFE_INTEGER},raw.completedByForm[1]]},adm]
  ];
  for(const [r,a] of controls){let rejected=false;try{normalizeCompletedHistogram(referenceId,ref,r,a)}catch{rejected=true}eq(rejected,true);rejections++}
  return {status:"PASS",checks,scenarios,rejections};
}
export function selfTest(){
  let checks=0,scenarios=0,rejections=0;
  const eq=(a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error("self-test mismatch");checks++};
  const fixed=["a","b","c"],ref="reference-test";
  const mk=(id,forms)=>({runId:id,evidenceId:"evidence-"+id,referenceId:ref,status:"PASS",exitCode:0,forms,completed:forms.length,nominalClt:forms.length*2,observedClt:null});
  const subsets=Array.from({length:7},(_,i)=>fixed.filter((_,k)=>((i+1)>>k)&1));
  for(const a of subsets)for(const b of subsets)for(const c of subsets){
    const x=mk("x",a),y=mk("y",b),z=mk("z",c);
    const expected=fixed.filter(f=>a.includes(f)||b.includes(f)||c.includes(f));
    const v=aggregateApprovedReports(ref,fixed,[x,y,z]);
    const w=aggregateApprovedReports(ref,fixed,[z,x,y,x]);
    eq(v.coveredForms,expected);eq(v.remainingForms,fixed.filter(f=>!expected.includes(f)));
    eq(v.completed,a.length+b.length+c.length);eq(v.nominalClt,2*v.completed);
    eq(v.overlappingFormPlacements,v.completed-expected.length);eq(v.observedClt,null);
    eq(w.coveredForms,v.coveredForms);eq(w.completed,v.completed);eq(w.nominalClt,v.nominalClt);
    eq(w.duplicateReports,1);eq(w.distinctReports,3);scenarios++;
  }
  const x=mk("x",["a"]),y=mk("y",["b"]);
  const controls=[()=>aggregateApprovedReports(ref,fixed,[{...x,status:"FAIL"}]),()=>aggregateApprovedReports(ref,fixed,[{...x,exitCode:1}]),()=>aggregateApprovedReports(ref,fixed,[{...x,observedClt:0}]),()=>aggregateApprovedReports(ref,fixed,[{...x,referenceId:"other"}]),()=>aggregateApprovedReports(ref,fixed,[{...x,forms:["d"]}]),()=>aggregateApprovedReports(ref,fixed,[{...x,forms:["a","a"]}]),()=>aggregateApprovedReports(ref,fixed,[{...x,forms:[]}]),()=>aggregateApprovedReports(ref,fixed,[{...x,completed:0}]),()=>aggregateApprovedReports(ref,fixed,[{...x,nominalClt:0}]),()=>aggregateApprovedReports(ref,fixed,[{...x,completed:1.5}]),()=>aggregateApprovedReports(ref,fixed,[x,{...x,nominalClt:3}]),()=>aggregateApprovedReports(ref,fixed,[x,{...y,evidenceId:x.evidenceId}]),()=>aggregateApprovedReports(ref,["a","a"],[]),()=>aggregateApprovedReports(ref,fixed,[{...x,completed:Number.MAX_SAFE_INTEGER,nominalClt:Number.MAX_SAFE_INTEGER},y]),()=>aggregateApprovedReports(ref,fixed,[{...x,evidenceId:""}])];
  for(const f of controls){let rejected=false;try{f()}catch{rejected=true}eq(rejected,true);rejections++}
  const empty=aggregateApprovedReports(ref,fixed,[]);eq(empty.coveredCount,0);eq(empty.remainingCount,3);eq(empty.nominalClt,0);
  return {status:"PASS",checks,scenarios,rejections};
}
if(process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href){
  const test=selfTest();
  const completionTest=completionImportSelfTest();
  if(process.argv[2]==="--completed-report"){
    if(process.argv.length!==6)throw Error("usage: --completed-report reference.json raw-report.json admission.json");
    const rawRef=readFileSync(process.argv[3]);
    const referenceId=createHash("sha1").update("blob "+rawRef.length+"\0").update(rawRef).digest("hex");
    const referenceForms=JSON.parse(rawRef).forms;
    const raw=JSON.parse(readFileSync(process.argv[4],"utf8"));
    const admission=JSON.parse(readFileSync(process.argv[5],"utf8"));
    console.log(JSON.stringify({test,completionTest,normalized:normalizeCompletedHistogram(referenceId,referenceForms,raw,admission)},null,2));
  }
  else if(process.argv[2]){const input=JSON.parse(readFileSync(process.argv[2],'utf8'));console.log(JSON.stringify({test,result:aggregateApprovedReports(input.referenceId,input.fixedIds,input.reports)},null,2));}
  else console.log(JSON.stringify(test));
}

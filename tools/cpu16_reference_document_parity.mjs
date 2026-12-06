// Offline reference-data validator comparison; no CPU execution.
import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";
import {readFileSync} from "node:fs";
import {fileURLToPath} from "node:url";
import {validateReferenceDocument, testReferenceDocument} from "./cpu16_reference_document_validator.mjs";

const sources=[], js=[];
function record(source){
  sources.push(source);
  try {
    const value=validateReferenceDocument(source);
    js.push(value);
    return value;
  } catch(e) {
    js.push(null);
    throw e;
  }
}
const suite=testReferenceDocument(record);
assert.equal(suite.checks,60);
assert.equal(suite.passed,60);
const base=JSON.parse(sources[0]);
const full=js[0];
const extras=[
  ["BOM whitespace", "\ufeff", null],
  ["NEL non-whitespace", "\u0085", full],
  ["FS non-whitespace", "\u001c", full],
  ["NBSP whitespace", "\u00a0", null],
  ["ordinary text", " test ", full]
];
for(const [name,policy,expected] of extras){
  let actual=null;
  try {actual=record(JSON.stringify({...base,policy}));} catch {}
  assert.deepEqual(actual,expected,name);
}
for(const [name,doc] of [
  ["boolean count",{...base,counts:{...base.counts,fixed:true}}],
  ["boolean version",{...base,schema_version:true}]
]){
  let actual=null;
  try {actual=record(JSON.stringify(doc));} catch {}
  assert.equal(actual,null,name);
}
const reference=readFileSync(new URL("../docs/en/cpu16-timing-reference-v1.json",import.meta.url),"utf8");
const accepted=record(reference);
assert.deepEqual(accepted,{rows:842,fixedCount:793,nonfixedCount:49,fixedSubtotalClt:4578,totalClt:null});
const exe=process.argv[2]??"python";
const args=[...process.argv.slice(3),fileURLToPath(new URL("./cpu16_reference_document_validator.py",import.meta.url))];
const run=spawnSync(exe,args,{input:JSON.stringify(sources),encoding:"utf8",env:{...process.env,PYTHONUTF8:"1"},maxBuffer:4*1024*1024});
if(run.error) throw run.error;
assert.equal(run.status,0,run.stderr);
const py=run.stdout.trim().split(/\r?\n/).map(line=>JSON.parse(line));
assert.equal(py.length,js.length);
for(let i=0;i<js.length;i++) assert.deepEqual(py[i],js[i],"case "+i);
console.log(JSON.stringify({status:"PASS",node:process.version,syntheticCases:js.length-1,catalogueCases:1,parityCases:js.length,accepted:js.filter(x=>x!==null).length,rejected:js.filter(x=>x===null).length,newUniqueCPUCoverage:0},null,2));

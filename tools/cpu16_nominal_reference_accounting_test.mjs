import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';

const helper = new URL('./cpu16_nominal_reference_accounting.mjs', import.meta.url);
const reference = new URL('../docs/en/cpu16-timing-reference-v1.json', import.meta.url);
const blob = bytes => createHash('sha1').update(`blob ${bytes.length}\0`).update(bytes).digest('hex');
const pins = {helper:'e1141e9f83339dac424dedb2f4255760d0f088e2',reference:'5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14'};
const helperBytes = readFileSync(helper);
assert.equal(blob(helperBytes), pins.helper, 'helper Git blob');
const {accountReferenceRows} = await import(helper.href);
const projection = process.argv.includes('--projection');
if (process.argv.slice(2).some(a => a !== '--projection')) throw new Error('Unknown argument');
const histogram = {'fixed:2':124,'fixed:4':71,'fixed:6':444,'fixed:8':126,'fixed:10':15,'fixed:12':6,'fixed:14':1,'fixed:16':2,'fixed:22':2,'fixed:24':1,'fixed:38':1,conditional_reference:30,parameterized_reference:2,entry_only_reference:1,restricted_source_order:14,restricted_iteration:1,not_applicable:1};
let rows, referenceBlob = null;
if (projection) {
  rows = Object.entries(histogram).flatMap(([key,n]) => Array.from({length:n}, () => key.startsWith('fixed:') ? {kind:'fixed',fixed_clt:Number(key.slice(6))} : {kind:key,fixed_clt:null}));
} else {
  const bytes = readFileSync(reference);
  referenceBlob = blob(bytes);
  assert.equal(referenceBlob,pins.reference,'reference Git blob');
  const doc = JSON.parse(bytes.toString('utf8'));
  assert.equal(Object.keys(doc.forms).length,842);
  for (const k of ['278A','279A','27AA']) assert.equal(doc.forms[k].fixed_clt,6);
  rows = Object.values(doc.forms);
}
const observed = {};
for (const r of rows) {
  const k = r.kind === 'fixed' ? `fixed:${r.fixed_clt}` : r.kind;
  observed[k] = (observed[k] || 0)+1;
}
assert.deepEqual(observed,histogram,'reference histogram');
let checks = 0;
const eq = (a,b) => { assert.deepEqual(a,b); checks++; };
const fixed = rows.filter(r => r.kind === 'fixed');
for (const r of rows) eq(accountReferenceRows([r]),r.kind === 'fixed' ? {fixedCount:1,nonfixedCount:0,fixedSubtotalClt:r.fixed_clt,totalClt:r.fixed_clt} : {fixedCount:0,nonfixedCount:1,fixedSubtotalClt:0,totalClt:null});
eq(accountReferenceRows(fixed),{fixedCount:793,nonfixedCount:0,fixedSubtotalClt:4578,totalClt:4578});
eq(accountReferenceRows(rows),{fixedCount:793,nonfixedCount:49,fixedSubtotalClt:4578,totalClt:null});
eq(accountReferenceRows([...rows].reverse()),accountReferenceRows(rows));
eq(accountReferenceRows([]),{fixedCount:0,nonfixedCount:0,fixedSubtotalClt:0,totalClt:0});
for (const bad of [null,{},[{kind:'unknown',fixed_clt:null}],[{kind:'fixed',fixed_clt:0}],[{kind:'fixed',fixed_clt:3}],[{kind:'fixed',fixed_clt:-2}],[{kind:'fixed',fixed_clt:2.5}],[{kind:'conditional_reference',fixed_clt:2}],[null],[{kind:'fixed',fixed_clt:Number.MAX_SAFE_INTEGER-1},{kind:'fixed',fixed_clt:2}]]) { assert.throws(() => accountReferenceRows(bad)); checks++; }
console.log(JSON.stringify({status:'PASS',node:process.version,mode:projection?'histogram projection':'exact catalogue',helperBlob:blob(helperBytes),referenceBlob,checks,rows:rows.length,fixedRows:fixed.length,nonfixedRows:rows.length-fixed.length,catalogueSubtotalClt:4578,totalClt:null,newUniqueCoverage:0},null,2));

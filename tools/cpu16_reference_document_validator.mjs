// Offline documentary JSON validation only. Requires JSON.parse source context.
export function validateReferenceDocument(source) {
  if(typeof source!=="string") throw new TypeError("Expected JSON text");
  const fail = message => { throw new Error(message); };
  const kinds=["fixed","conditional_reference","parameterized_reference","entry_only_reference","restricted_source_order","restricted_iteration","not_applicable"];
  const rootFields=["schema_version","scope","units","source_commit","source_matrix_blob","isa_blob","reference_closure","policy","counts","forms"];
  const rowFields=["bytes","fixed_clt","kind","mnemonic","mode","reference"];
  const object = x => x!==null && typeof x==="object" && !Array.isArray(x);
  const exact = (x,fields) => object(x)&&Object.keys(x).length===fields.length&&fields.every(k=>Object.hasOwn(x,k));
  let sourceContext=false;
  JSON.parse("0",(k,v,c)=>{sourceContext=c?.source==="0";return v;});
  if(!sourceContext) fail("JSON source context unavailable");
  const doc=JSON.parse(source,(k,v,c)=>{
    if(typeof v==="number"&&(!Number.isSafeInteger(v)||!/^(0|[1-9][0-9]*)$/.test(c?.source??""))) fail("Noncanonical numeric token");
    return v;
  });
  const stack=[];
  let prior=null;
  for(const m of source.matchAll(/"(?:\\.|[^"\\])*"|[{}\[\]:,]|-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?|true|false|null/g)){
    const t=m[0];
    if(t==="{") stack.push(new Set());
    else if(t==="[") stack.push(null);
    else if(t==="}"||t==="]") stack.pop();
    else if(t===":"){
      const k=JSON.parse(prior);
      const scope=stack.at(-1);
      if(scope.has(k)) fail("Duplicate object key");
      scope.add(k);
    }
    prior=t;
  }
  if(!exact(doc,rootFields)) fail("Root shape");
  if(doc.schema_version!==1||doc.units!=="CPU16 system clocks (CLT)") fail("Schema version or units");
  for(const k of ["scope","reference_closure","policy"]) if(typeof doc[k]!=="string"||!doc[k].trim()) fail("Metadata text");
  for(const k of ["source_commit","source_matrix_blob","isa_blob"]) if(typeof doc[k]!=="string"||!/^[0-9a-f]{40}$/.test(doc[k])) fail("Source identifier format");
  if(!exact(doc.counts,kinds)||!object(doc.forms)) fail("Counts or forms shape");
  const counts=Object.fromEntries(kinds.map(k=>[k,0]));
  let subtotal=0;
  for(const row of Object.values(doc.forms)){
    if(!exact(row,rowFields)) fail("Record shape");
    for(const k of ["mnemonic","mode","reference"]) if(typeof row[k]!=="string") fail("Record text");
    if(!Number.isSafeInteger(row.bytes)||row.bytes<1||!kinds.includes(row.kind)) fail("Record fields");
    if(row.kind==="fixed"){
      if(!Number.isSafeInteger(row.fixed_clt)||row.fixed_clt<=0||row.fixed_clt%2!==0) fail("Fixed scalar");
      subtotal+=row.fixed_clt;
      if(!Number.isSafeInteger(subtotal)) fail("Subtotal overflow");
    }else if(row.fixed_clt!==null) fail("Nonfixed scalar");
    counts[row.kind]++;
  }
  for(const k of kinds) if(doc.counts[k]!==counts[k]) fail("Count mismatch");
  return {rows:Object.keys(doc.forms).length,fixedCount:counts.fixed,nonfixedCount:Object.keys(doc.forms).length-counts.fixed,fixedSubtotalClt:subtotal,totalClt:Object.keys(doc.forms).length===counts.fixed?subtotal:null};
}

export function testReferenceDocument(validate){
  const kinds=["fixed","conditional_reference","parameterized_reference","entry_only_reference","restricted_source_order","restricted_iteration","not_applicable"];
  const row={bytes:2,fixed_clt:2,kind:"fixed",mnemonic:"example",mode:"example",reference:"example"};
  const base={schema_version:1,scope:"test",units:"CPU16 system clocks (CLT)",source_commit:"a".repeat(40),source_matrix_blob:"b".repeat(40),isa_blob:"c".repeat(40),reference_closure:"test",policy:"test",counts:Object.fromEntries(kinds.map(k=>[k,k==="fixed"?1:0])),forms:{a:row}};
  const sample=JSON.stringify(base);
  const results=[];
  const check=(name,source,expected)=>{
    let result=null,accepted=false;
    try{result=validate(source);accepted=true;}catch{}
    results.push({name,pass:expected===null?!accepted:accepted&&JSON.stringify(result)===JSON.stringify(expected)});
  };
  const edit=(name,mutate,expected=null)=>{const d=JSON.parse(sample);mutate(d);check(name,JSON.stringify(d),expected);};
  const full={rows:1,fixedCount:1,nonfixedCount:0,fixedSubtotalClt:2,totalClt:2};
  check("base",sample,full);
  edit("empty",d=>{d.forms={};d.counts.fixed=0;},{rows:0,fixedCount:0,nonfixedCount:0,fixedSubtotalClt:0,totalClt:0});
  for(const kind of kinds.slice(1)) edit("valid "+kind,d=>{d.forms.b={...row,kind,fixed_clt:null};d.counts[kind]=1;},{rows:2,fixedCount:1,nonfixedCount:1,fixedSubtotalClt:2,totalClt:null});
  edit("largest fixed",d=>{d.forms.a.fixed_clt=9007199254740990;},{...full,fixedSubtotalClt:9007199254740990,totalClt:9007199254740990});
  for(const field of Object.keys(base)) edit("missing root "+field,d=>{delete d[field];});
  for(const field of Object.keys(row)) edit("missing row "+field,d=>{delete d.forms.a[field];});
  edit("extra root",d=>{d.extra=1;});
  edit("extra row",d=>{d.forms.a.extra=1;});
  edit("wrong version",d=>{d.schema_version=2;});
  edit("wrong units",d=>{d.units="other";});
  edit("bad identifier",d=>{d.source_commit="short";});
  edit("empty policy",d=>{d.policy="";});
  edit("array forms",d=>{d.forms=[];});
  edit("array row",d=>{d.forms.a=[];});
  edit("unknown kind",d=>{d.forms.a.kind="unknown";});
  edit("boolean scalar",d=>{d.forms.a.fixed_clt=true;});
  edit("odd scalar",d=>{d.forms.a.fixed_clt=3;});
  edit("zero size",d=>{d.forms.a.bytes=0;});
  edit("wrong count",d=>{d.counts.fixed=2;});
  edit("missing count",d=>{delete d.counts.fixed;});
  edit("extra count",d=>{d.counts.extra=0;});
  edit("overflow subtotal",d=>{d.forms.a.fixed_clt=9007199254740990;d.forms.b={...row};d.counts.fixed=2;});
  for(const kind of kinds.slice(1)) edit("nonnull "+kind,d=>{d.forms.a.kind=kind;d.counts.fixed=0;d.counts[kind]=1;});
  for(const token of ["2.0","2e0","2.0000000000000001","-2","9007199254740992","1e400"]) check("token "+token,sample.replace('"fixed_clt":2','"fixed_clt":'+token),null);
  check("duplicate root",sample.replace('"schema_version":1','"schema_version":1,"schema_version":1'),null);
  check("duplicate record",sample.replace('"forms":{','"forms":{"a":{},'),null);
  check("duplicate field",sample.replace('"fixed_clt":2','"fixed_clt":2,"fixed_clt":2'),null);
  check("escaped duplicate",sample.replace('"fixed_clt":2','"fixed_clt":2,"fixed_\\u0063lt":2'),null);
  check("duplicate count",sample.replace('"fixed":1','"fixed":1,"fixed":1'),null);
  check("invalid JSON",sample.slice(0,-1),null);
  check("non-text",null,null);
  return {checks:results.length,passed:results.filter(x=>x.pass).length,failed:results.filter(x=>!x.pass).map(x=>x.name)};
}

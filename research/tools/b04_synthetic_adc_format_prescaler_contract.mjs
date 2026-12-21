// Standalone nominal ADC arithmetic; MC68HC16ZUM Tables 8-3, 8-9.
// Fixed divider phase supplied by fixture. No MMIO access, register side effects, or hardware timing claim.
function run(){
  // Standalone nominal arithmetic model; no firmware or device interface.
  const counts={};
  const ck=(k,v)=>{if(!v)throw Error("FAIL "+k);counts[k]=(counts[k]||0)+1;};
  const divisor=p=>{if(!Number.isInteger(p)||p<1||p>31)throw RangeError("reserved or invalid PRS");return 2*(p+1);};
  class Divider{
    constructor(p,phase){this.d=divisor(p);this.phase=phase;this.edges=0;}
    advance(cycles){const total=this.phase+cycles;this.edges+=Math.floor(total/this.d);this.phase=total%this.d;}
  }
  let histories=0;
  for(let p=1;p<=31;p++){
    const d=divisor(p);
    ck("divider_reference",d===4+2*(p-1));
    for(let phase=0;phase<d;phase++)for(const total of [0,1,d-1,d,d+1,3*d+7]){
      const a=new Divider(p,phase),b=new Divider(p,phase);
      a.advance(total);
      for(let i=0;i<total;i++)b.advance(1);
      let oraclePhase=phase,oracleEdges=0;
      for(let i=0;i<total;i++){if(++oraclePhase===d){oraclePhase=0;oracleEdges++;}}
      ck("edges",a.edges===oracleEdges);
      ck("phase",a.phase===oraclePhase);
      ck("chunk_edges",a.edges===b.edges);
      ck("chunk_phase",a.phase===b.phase);
      histories++;
    }
  }
  let rejected=false;try{divisor(0);}catch(e){rejected=e instanceof RangeError;}ck("reserved_zero",rejected);
  const eligible=[];for(let p=1;p<=31;p++){const f=16780000/divisor(p);if(f>=500000&&f<=2100000)eligible.push(p);}
  ck("frequency_domain",eligible.join(",")==="3,4,5,6,7,8,9,10,11,12,13,14,15");
  function encode(code,bits,format){
    if(format==="right")return code;
    const left=code<<(16-bits);
    if(format==="unsigned_left")return left;
    if(format==="signed_left")return left^0x8000;
    throw Error("format");
  }
  let formatCases=0;
  for(const bits of [8,10])for(let code=0;code<2**bits;code++){
    const scale=2**(16-bits);
    for(const format of bits===8?["signed_left"]:["right","unsigned_left","signed_left"]){
      const word=encode(code,bits,format);
      const expected=format==="right"?code:format==="unsigned_left"?code*scale:((code-2**(bits-1))*scale+65536)%65536;
      ck("word_format",word===expected);
      ck("byte_representation",((word>>>8)*256+(word&255))===expected);
      ck("unused_bits_zero",format==="right"?word<2**bits:word%scale===0);
      if(format==="signed_left")ck("signed_numeric", (word>=32768?word-65536:word)===(code-2**(bits-1))*scale);
      formatCases++;
    }
  }
  return {dividerHistories:histories,formatCases,eligible,assertions:Object.values(counts).reduce((a,b)=>a+b,0),counts};
}
console.log(JSON.stringify(run(), null, 2));

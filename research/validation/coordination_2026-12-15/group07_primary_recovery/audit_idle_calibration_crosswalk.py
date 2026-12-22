#!/usr/bin/env python3
"""Inert audit: exact ROM bytes and archived observations. No native qualification."""
import argparse,collections,csv,hashlib,io,json,pathlib,sys,zipfile
ROM='aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38'
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def load(p,expected):
    b=p.read_bytes();need(sha(b)==expected,'archive hash')
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        need(z.testzip() is None,'CRC')
        f={n:z.read(n) for n in z.namelist()}
    s=json.loads(f['summary.json']);need(s['rom_sha256']==ROM,'ROM pin')
    need(s['runner_sha256']==sha(f['runner.py']),'runner hash')
    return s,f
def main():
    a=argparse.ArgumentParser();a.add_argument('pins',type=pathlib.Path);a.add_argument('iac',type=pathlib.Path);a.add_argument('battery',type=pathlib.Path);p=a.parse_args()
    rom=(p.pins/'05269854.bin').read_bytes();need(len(rom)==131072 and sha(rom)==ROM,'ROM identity')
    sys.path.insert(0,str(p.pins/'tools'));import cpu16
    def decode(start,end):
        out=[]
        while start<end:
            i=cpu16.decode(rom,start);need(i is not None,'decode');out.append(str(i));start+=i.size
        need(start==end,'instruction boundary')
        return out
    tables={}
    for addr,expected,kind in [(0x1f76,bytes([2,128,99,115,121,117]),'rate'),(0x1f9c,bytes([1,128,255,136]),'rate'),(0xee2,bytes([4,128,99,96,146,40,177,16,205,1]),'factor')]:
        b=rom[addr:addr+len(expected)];need(b==expected,'table bytes')
        tables[hex(addr)]=dict(bytes=b.hex(),points=[dict(x_raw=x,x_degC=x-128,y_raw=y,**({'rate_signed_code':y-128} if kind=='rate' else {'factor':y/256})) for x,y in zip(b[2::2],b[3::2])])
    decoded={hex(a):decode(a,b) for a,b in [(0x1194c,0x11984),(0x11128,0x11166),(0x0a45c,0x0a460),(0x0cf8a,0x0cf9a)]}
    i,f=load(p.iac,'673ab37eeccb4620fdf45b50f03e675374fde5ae6c0bfee5f229e2ecdfac1b3a')
    rows=list(csv.DictReader(io.StringIO(f['trace.csv'].decode())))
    need(dict(collections.Counter(r['event'] for r in rows))==i['events'],'IAC events')
    need(b'"coolant":0x333' in f['runner.py'] and b'"rate_candidate":0x65e' in f['runner.py'] and b'"rate_filtered_candidate":0x65c' in f['runner.py'],'IAC mappings')
    active=[r for r in rows if r['active']=='1'];need(len(rows)==3445 and len(active)==3444 and {r['coolant'] for r in active}=={'154'},'IAC scope')
    need(i['status']=='BLOCKED_OR_FAIL' and i['division_overflows']==[42004],'IAC blocked status')
    b,g=load(p.battery,'19c473d5ea95dac284735736d2b18a54eca55f3de7dc9b66d70b684fcb5b5a09')
    need(json.loads(g['observations.json'])['result']==b,'battery observations match summary')
    need(b['correction_boundary_matches']==5 and b['passes']==40,'battery scope')
    print(json.dumps(dict(status='STATIC_AND_ARCHIVED_OBSERVATION_AUDIT_PASS',rom_sha256=ROM,owner_calibration_commit='b9a5857d0844303a58a79f442d3651c0ae73b612',tables=tables,decoded=decoded,iac=dict(status=i['status'],rows=len(rows),post_boot_rows=len(active),coolant_raw=154,coolant_degC=26,rate_candidate_address='0x065e',rate_filtered_candidate_address='0x065c',comparator_address='0x0690',comparator_observed=False,division_overflows=i['division_overflows']),battery=dict(status=b['status'],passes=b['passes'],correction_boundary_matches=b['correction_boundary_matches'],observed_tables=list(b['table_points']),heat_factor_0ee2_observed=False),native_requalification=False,physical='DEFERRED',additive_global_coverage=0),indent=2))
if __name__=='__main__':main()

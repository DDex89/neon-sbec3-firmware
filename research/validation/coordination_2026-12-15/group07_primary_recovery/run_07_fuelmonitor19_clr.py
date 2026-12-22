#!/usr/bin/env python3
"""G07 natural FuelSenderMonitor threshold on exact stock ROM; no RAM forcing."""
import argparse, datetime, hashlib, json, platform, sys, traceback, zipfile
from pathlib import Path
from collections import Counter
BASE='ad00ed9cdadcbedd02a4c4e3d37b2f8486296159'
ROM='aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38'
PINS={
 'roms/README.md':'15e1b33b1b4506e1db919eae96b637aac0ca9807',
 'tools/cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085',
 'tools/cpu16sim.py':'fc1b15e450d526cf81a9bdaf00ff4718e1f61e0f',
 'tools/cpu16frames.py':'2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7',
 'tools/cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742',
 'tools/crank_cam_fixture.py':'0606c72040bd8cf16b8ea544c07c9cc3f644eca7',
 'src/05269854/bank0.asm':'a29905d26d99f79d36cf41ae991b0f764dea5b11',
 'src/05269854/bank1.asm':'d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26',
 'src/05269854/00_equates.asm':'e510d3e87bda0bd149d810dd883fd147888086f1',
 'third_party/ecu-test-bench/NEON_420A_CANDIDATE_01.json':'47399df4e92b60eaaba2f3d7fe7594f48b8c7c9c'}
FSYS=16777216
PASSES=3136
SELECTED={0x18bc4,0x18bde,0x18be2,0x18be6,0x18bea,0x18c02,0x18c24,0x18c28,0x18c2e,0x18c34,0x18c38,0x18c40,0x18c46,0x18c4c,0x18c58,0x18d1c}
OFF={'counter_hi':0x10b,'counter_lo':0x10c,'filtered':0x24b,'reference':0x24a,'raw':0x328,'corrected':0x46c,'correction':0x46b,'battery':0x317,'fault_flags':0x146}
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def req(ok,msg):
    if not ok:raise AssertionError(msg)
def snap(c):return dict(clock=c.clk,**{k:c.ram_byte(v) for k,v in OFF.items()})
def main(root,out):
    image=(root/'05269854.bin').read_bytes();req(len(image)==131072 and sha(image)==ROM,'ROM pin');req(all(blob((root/p).read_bytes())==v for p,v in PINS.items()),'source pins')
    sys.path.insert(0,str(root/'tools'))
    from crank_cam_fixture import Bench,Timeline,labels,apply_image_profile,adc_mux
    from cpu16 import decode
    eq=labels('05269854');req(apply_image_profile(image,eq),'profile')
    req(adc_mux(image,'05269854',eq)[(2,7)]=='$0328','raw mux')
    req(image[0x32b]&2 and image[0x3d34]==12 and image[0x3d35]==5 and image[0x3d36]==230,'monitor calibration')
    req(decode(image,0x18be6).mn=='LBCS' and decode(image,0x18c58).mn=='JSR','monitor decode')
    events=[];bounds=[];counter_writes=[]
    class Observer(Bench):
        active=False; idx=-1;current=None
        def step(self,pc):
            self.current=pc
            r=dict(pc=pc,index=self.idx,a=self.a,b=self.b,iy=self.iy,before=snap(self)) if self.active and pc in SELECTED else None
            super().step(pc)
            if r is not None:
                r.update(after=snap(self),next_pc=(self.pk<<16)|self.pc,a_out=self.a,b_out=self.b,iy_out=self.iy)
                events.append(r)
            self.current=None
        def wb(self,a,v):
            a&=0xfffff
            if self.active and a==0xf810b:
                old=self.ram_byte(0x10b);super().wb(a,v);counter_writes.append(dict(index=self.idx,pc=self.current,clock=self.clk,old=old,new=self.ram_byte(0x10b),lo=self.ram_byte(0x10c)))
            else:super().wb(a,v)
    c=Observer(image,eq,{'crank':1,'cam':1},[],Timeline([(0,800),(720,800)],FSYS),500,{'BatteryVolts':227,'$0328':0},FSYS);c.div_policy='halt'
    result=dict(status='BLOCKED_OR_FAIL',source_pin=BASE,rom_sha256=ROM,source_pins=PINS,runner_sha256=sha(Path(__file__).read_bytes()),requested_passes=PASSES,fixture='no crank/cam edges; raw mux $0328=0 and BatteryVolts=227; no state forcing',physical='DEFERRED',additive_global_coverage=0)
    error=None
    out.mkdir(exist_ok=True,parents=True)
    def archive(path,status):
        r=dict(result,status=status,completed_passes=len(bounds),counter_writes=counter_writes,cam_errors=c.cam_err_events,div_overflows=c.div_overflows,faults=c.faults,environment=platform.platform()+' '+sys.version)
        obs=dict(summary=r,bounds=bounds,events=events,error=error)
        payload={'summary.json':json.dumps(r,indent=2).encode(),'observations.json':json.dumps(obs,separators=(',',':')).encode(),'runner.py':Path(__file__).read_bytes()}
        tmp=path.with_suffix('.tmp')
        with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
            for k,v in payload.items():z.writestr(k,v)
            z.writestr('SHA256SUMS.txt',''.join(sha(v)+'  '+k+'\n' for k,v in sorted(payload.items())))
        tmp.replace(path)
    try:
        req(c.boot(FSYS//2)==0xd0ae,'MAIN boot')
        result['boot']=snap(c);c.active=True
        for i in range(PASSES):
            c.idx=i;begin=c.clk;c.run(begin+1);req(c.run(begin+FSYS,stop_pc=0xd0ae),'MAIN pass bound')
            bounds.append(dict(index=i,**snap(c)))
            if (i+1)%256==0:
                archive(out/'FUELMONITOR19_CLR_PREFIX.zip','INCOMPLETE_PREFIX')
                print('PASS',i+1,'counter',c.ram_byte(0x10b),flush=True)
        req(not c.div_overflows and not c.cam_err_events,'model errors')
        req(bytes(c.mem[:len(image)])==image,'ROM immutability')
        req(all(b['counter_hi']==min(255,(b['index']+1)//256) and b['counter_lo']==(b['index']+1)%256 for b in bounds),'natural counter crosswalk')
        admitted=[r for r in events if r['pc']==0x18be6 and r['before']['counter_hi']>=12]
        rejects=[r for r in events if r['pc']==0x18be6 and r['before']['counter_hi']<12]
        lows=[r for r in events if r['pc']==0x18c58]
        req(admitted and rejects,'both threshold outcomes')
        req(all(r['next_pc']==0x18d1c for r in rejects) and all(r['next_pc']==0x18bea for r in admitted),'threshold branches')
        req(all(r['before']['counter_hi']>=12 and 202<=r['before']['battery']<242 and r['before']['filtered']<5 and r['iy']==0x3ad7 for r in lows),'low branch context')
        result.update(status='NATIVE_FUELMONITOR19_SCOPED_PASS' if lows else 'NATIVE_FUELMONITOR19_THRESHOLD_ONLY',admitted=len(admitted),rejected=len(rejects),low_report_calls=len(lows),first_admitted_pass=admitted[0]['index'],first_low_pass=lows[0]['index'] if lows else None)
    except Exception:
        error=traceback.format_exc();print(error,flush=True)
    result.update(completed_passes=len(bounds),counter_writes=counter_writes,cam_errors=c.cam_err_events,div_overflows=c.div_overflows,faults=c.faults,environment=platform.platform()+' '+sys.version)
    obs=dict(summary=result,bounds=bounds,events=events,error=error)
    payload={'summary.json':json.dumps(result,indent=2).encode(),'observations.json':json.dumps(obs,separators=(',',':')).encode(),'runner.py':Path(__file__).read_bytes()}
    out.mkdir(exist_ok=True,parents=True);path=out/('07_FUELMONITOR19_CLR_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.zip')
    with zipfile.ZipFile(path,'x',zipfile.ZIP_DEFLATED) as z:
        for k,v in payload.items():z.writestr(k,v)
        z.writestr('SHA256SUMS.txt',''.join(sha(v)+'  '+k+'\n' for k,v in sorted(payload.items())))
    print(json.dumps(result,indent=2),flush=True);print(path,sha(path.read_bytes()),flush=True)
    return 0 if result['status'].startswith('NATIVE_') else 1
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--pinned-local',nargs=2,required=True);a=p.parse_args();sys.exit(main(*(Path(x).resolve() for x in a.pinned_local)))

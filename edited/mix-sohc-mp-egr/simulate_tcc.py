#!/usr/bin/env python3
"""R&D: run the stock torque converter lock-up routines of family C (TccEnableUpdate $1A1B8,
TccLockupControl $1A210) in the CPU16 simulator on MIX-SOHC-MP-EGR MT and ATX.

    python3 simulate_tcc.py <folder with MIX-SOHC-MP-EGR-MT.bin MIX-SOHC-MP-EGR-ATX.bin> [old ATX .bin]

Only these two routines run; inputs are written to RAM before every call (one call = one main-loop
pass, MainLoopCounter steps by one). EquipmentFlags bit 5 starts as Options0324 bit 1, as Reset
sets it. The lock-up flag is FanBusFlags bit 7 (set = off). Writes simulation_tcc.txt/json.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
from cpu16sim import CPU

ENABLE, LOCKUP = 0x1A1B8, 0x1A210
R = dict(CoolantTemp=0x0C, MainLoopCounter=0x11, VehicleSpeed=0x18, DriveFlags=0x1D, EngineStateFlags=0x20,
         SensorFaultFlags=0x23, ThrottleState=0x25, EquipmentFlags=0x56, TransmissionType=0x57,
         FaultSet00=0x21C, FaultSet05=0x221, FaultSet0F=0x22B, ActuatorTest=0x4E7, FanBusFlags=0x526,
         SwitchInputs=0x531, ThrottleAboveClosed=0x549, Map=0x552, TccApplyTimer=0x5AE, TccMapRef=0x5AF,
         BrakeOnTime=0x5B0, BusMsgBEFlags=0x6D2)
CRUISE = dict(CoolantTemp=0xD0, VehicleSpeed=120, DriveFlags=0x20, EngineStateFlags=0x80, SensorFaultFlags=0,
              ThrottleState=0x80, FaultSet00=0, FaultSet05=0, FaultSet0F=0, ActuatorTest=0, SwitchInputs=0,
              ThrottleAboveClosed=40, Map=60, BrakeOnTime=0, BusMsgBEFlags=0)
# condition applied after lock-up is on: (label, RAM changes)
EVENTS = [('brake pressed', dict(SwitchInputs=0x01, BrakeOnTime=0)),
          ('throttle closed', dict(ThrottleState=0x00, ThrottleAboveClosed=0)),
          ('wide open throttle', dict(ThrottleAboveClosed=200, Map=95)),
          ('shift to P/N', dict(DriveFlags=0x00)),
          ('cold engine', dict(CoolantTemp=0x80)),
          ('MAP rise of 60 at low speed', dict(VehicleSpeed=100, Map=120)),
          ('MAP sensor fault', dict(SensorFaultFlags=0x20)),
          ('low speed, light throttle', dict(VehicleSpeed=60, ThrottleAboveClosed=40))]


class Car:
    def __init__(self, image):
        self.c = CPU(image, 0x800); self.d = image; self.loop = 0
        self.c.ram_byte(R['EquipmentFlags'], 0x20 if image[0x324] & 0x02 else 0)
        self.c.ram_byte(R['FanBusFlags'], 0xFF)         # Reset writes $FF to the output byte
        self.state = dict(CRUISE)

    def step(self, enable=True):
        for k, v in self.state.items(): self.c.ram_byte(R[k], v)
        self.c.ram_byte(R['MainLoopCounter'], self.loop & 0xFF); self.loop += 1
        if enable: self.c.call(ENABLE)
        self.c.call(LOCKUP)
        if self.state.get('_track_map', True):          # TccMapRef follows MAP in the routine itself
            pass
        return not self.c.ram_byte(R['FanBusFlags']) & 0x80

    def eq(self): return self.c.ram_byte(R['EquipmentFlags'])


def run(image):
    car = Car(image); res = {}
    car.step()
    eq = car.eq(); res['EquipmentFlags'] = '%02X' % eq
    res['TransmissionType'] = car.c.ram_byte(R['TransmissionType'])
    res['lock-up control on (EquipmentFlags bit 4)'] = bool(eq & 0x10)
    if not eq & 0x10:
        res['lock-up'] = 'never: TccLockupControl returns at once'
        return res
    n = None
    for p in range(1, 400):
        if car.step(): n = p; break
    res['steady cruise: passes until lock-up'] = n
    ev = {}
    for label, ch in EVENTS:
        c2 = Car(image); c2.step()
        while not c2.step(): pass
        c2.state.update(ch)
        off = not c2.step()
        back = None
        if off:
            c2.state = dict(CRUISE)
            for p in range(1, 400):
                if c2.step(): back = p; break
        ev[label] = dict(released=off, passes_to_lock_again=back)
    res['events'] = ev
    return res


if __name__ == '__main__':
    src = sys.argv[1]
    imgs = {k: open(os.path.join(src, 'MIX-SOHC-MP-EGR-%s.bin' % k), 'rb').read() for k in ('MT', 'ATX')}
    if len(sys.argv) > 2: imgs['ATX (old, Options0324 bit 1)'] = open(sys.argv[2], 'rb').read()
    out = {k: run(d) for k, d in imgs.items()}
    lines = []
    for k, r in out.items():
        lines.append('%s: EquipmentFlags %s, TransmissionType %d, lock-up control %s' % (
            k, r['EquipmentFlags'], r['TransmissionType'], 'on' if r['lock-up control on (EquipmentFlags bit 4)'] else 'off'))
        if 'events' in r:
            lines.append('  steady cruise (speed 120, throttle 40, MAP 60, warm, in gear): lock-up after %d passes'
                         % r['steady cruise: passes until lock-up'])
            for e, v in r['events'].items():
                lines.append('  %-26s %s' % (e + ':', ('released; locks again %d passes after cruise returns' % v['passes_to_lock_again'])
                                             if v['released'] else 'stays locked'))
    print('\n'.join(lines))
    open(os.path.join(src, 'simulation_tcc.txt'), 'w').write('\n'.join(lines) + '\n')
    json.dump(out, open(os.path.join(src, 'simulation_tcc.json'), 'w'), indent=1)

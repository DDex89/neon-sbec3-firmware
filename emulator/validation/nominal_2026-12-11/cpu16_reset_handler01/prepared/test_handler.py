"""Test the harness only using an interface double, not CPU16 qualification."""
import unittest
from types import SimpleNamespace
from reset_handler import FIXTURES, run_to_marker, expected_trace
from run_native import scenario

class Double:
    def __init__(self, vector):
        self.mem=bytearray(1<<20);self.mem[:len(vector)]=vector
        self.pk=self.pc=self.sk=self.sp=self.zk=self.iz=0
        self.xk=self.yk=self.ek=0
        self.d=self.e=self.ix=self.iy=self.am=self.hr=self.ir=self.xmsk=self.ymsk=self.sl=0
        self._ccr=0;self.steps=0;self.suspended=None;self._lpstop_ip=None
        self.reads=set();self.writes=set();self.bdm_enabled=False
    def ccr(self): return self._ccr&0xfff0|self.pk
    def set_ccr(self,v): self._ccr=v;self.pk=v&15
    def rw(self,a): self.reads.update((a,a+1));return int.from_bytes(self.mem[a:a+2],'big')
    def call(self,*a): raise AssertionError('call not allowed')
    def reset_regs(self): raise AssertionError('legacy reset not allowed')
    def step(self,pc):
        key=self.mem[pc:pc+2].hex().upper()
        raw=self.mem[pc:pc+4]; value=int.from_bytes(raw[2:],'big')
        nxt=pc+4
        if key.startswith('7A'):
            key='7A';nxt=int.from_bytes(raw[1:],'big');value=None
        elif key=='37FA':
            self.mem[value:value+2]=self.d.to_bytes(2,'big');self.writes.update((value,value+1));value=self.d
        else:
            setattr(self,{'37B5':'d','3735':'e','37BC':'ix','37BF':'sp'}[key],value)
        if value is not None:
            self._ccr &= ~0xe00
            if value==0:self._ccr|=0x400
            elif value>=0x8000:self._ccr|=0x800
        self.pk,self.pc=divmod(nxt,65536);self.ins=SimpleNamespace(key=key);self.steps+=1

class BadWrite(Double):
    def step(self,pc):
        super().step(pc); self.mem[0xf0000]^=1
class BadFlags(Double):
    def step(self,pc):
        super().step(pc); self._ccr^=0x100
class BadStack(Double):
    def step(self,pc):
        super().step(pc); self.sp-=2
class BadCount(Double):
    def step(self,pc): super().step(pc); self.steps-=1
class BadPC(Double):
    def step(self,pc): super().step(pc); self.pc+=2
class BadSuspend(Double):
    def step(self,pc): super().step(pc); self.suspended='WAI'

class Tests(unittest.TestCase):
    def test_all_double_fixtures(self):
        for f in FIXTURES:
            for kind in ('warm','power_on'):
                for flags in (0,0x7f00):
                    j=scenario(Double,f,kind,flags);self.assertEqual(j['steps'],6)
    def test_32_case_plan(self): self.assertEqual(len(FIXTURES)*2*2*2,32)
    def test_trace_example(self):
        t=expected_trace(FIXTURES[0],0x80e2)
        self.assertEqual([r['ccr'] for r in t],[0x84e2,0x84e2,0x88e2,0x80e2,0x80e2,0x80e3])
    def test_cross_bank(self):
        t=expected_trace(FIXTURES[1],0x80e2)
        self.assertEqual([x['pc'] for x in t],[0x2fffa,0x2fffe,0x30002,0x30006,0x3000a,0x3000e]);self.assertEqual(t[-1]['nextPc'],0x14000)
    def test_marker_zero_steps(self):
        c=Double(b'');self.assertEqual(run_to_marker(c,marker=0,max_steps=1,observe=lambda *a:self.fail()),0)
    def test_bad_marker(self):
        for m in (-1,1,0x100000):
            with self.assertRaises(ValueError):run_to_marker(Double(b''),marker=m,max_steps=1,observe=lambda *a:None)
    def test_bad_budget(self):
        with self.assertRaises(ValueError):run_to_marker(Double(b''),marker=2,max_steps=0,observe=lambda *a:None)
    def test_budget_exhausted(self):
        c=Double(bytes.fromhex('37b50000'))
        with self.assertRaisesRegex(RuntimeError,'budget'):run_to_marker(c,marker=8,max_steps=1,observe=lambda *a:None)
    def test_bad_write(self):
        with self.assertRaisesRegex(AssertionError,'memory change'):scenario(BadWrite,FIXTURES[0],'warm',0)
    def test_bad_flags(self):
        with self.assertRaises(AssertionError):scenario(BadFlags,FIXTURES[0],'warm',0)
    def test_bad_stack(self):
        with self.assertRaisesRegex(AssertionError,'SP'):scenario(BadStack,FIXTURES[0],'warm',0)
    def test_bad_count(self):
        with self.assertRaisesRegex(RuntimeError,'counter'):scenario(BadCount,FIXTURES[0],'warm',0)
    def test_bad_pc(self):
        with self.assertRaises(AssertionError):scenario(BadPC,FIXTURES[0],'warm',0)
    def test_bad_suspend(self):
        with self.assertRaisesRegex(RuntimeError,'suspended'):scenario(BadSuspend,FIXTURES[0],'warm',0)

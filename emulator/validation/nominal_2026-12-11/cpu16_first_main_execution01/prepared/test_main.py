import unittest
from types import SimpleNamespace
from reset_handler import FIXTURES
from main_execution import loop_bytes, oracle, execute_loop, scenario

class Double:
    """Interface double, not CPU16 implementation; consumes oracle rows."""
    def __init__(self,f,ccr,kind='warm',bad=None):
        self.f=f;self.mem=bytearray(1<<20);self.mem[f.scratch:f.scratch+2]=f.d.to_bytes(2,'big')
        self.pk,self.pc=f.main>>16,f.main&0xffff;self.status=ccr;self.d=f.d;self.steps=6;self.suspended=None
        self.reads=set();self.writes=set();self.bad=bad
        for n in ('e','ix','iy','iz','sp','sk','zk','xk','yk','ek','am','hr','ir','xmsk','ymsk','sl','bdm_enabled'):setattr(self,n,0)
        self.rows=oracle(f,ccr,f.d)
    def ccr(self):return self.status
    def step(self,pc):
        i=self.steps-6;w=self.rows[i];self.ins=SimpleNamespace(key=w['opcode']);self.pk,self.pc=w['nextPc']>>16,w['nextPc']&0xffff
        self.status=w['ccr'];self.d=w['d'];self.reads=set(w['reads']);self.writes=set(w['writes']);self.steps+=1
        if w['writes']:self.mem[self.f.scratch:self.f.scratch+2]=self.d.to_bytes(2,'big')
        if i==0 and self.bad=='memory':self.mem[0x123]^=1
        if i==0 and self.bad=='ccr':self.status^=0x100
        if i==0 and self.bad=='stack':self.sp+=2
        if i==0 and self.bad=='step':self.steps+=1
        if i==0 and self.bad=='read':self.reads.clear()
        if i==0 and self.bad=='suspend':self.suspended='WAI'

class Tests(unittest.TestCase):
    def test_encoding(self):
        b=loop_bytes(0x9000);self.assertEqual(b.hex(),'37f5900037b1000137fa9000b0ee');self.assertEqual(12+6+int.from_bytes(b[-1:],'big',signed=True),0)
    def test_oracle_values(self):
        for f in FIXTURES:
            rows=oracle(f,0x80e0|f.main>>16,f.d)
            self.assertEqual(len(rows),16);self.assertEqual([r['d'] for r in rows if r['opcode']=='37FA'],[(f.d+i)&65535 for i in range(1,5)])
            self.assertEqual(rows[-1]['nextPc'],f.main)
    def test_overflow(self):
        f=FIXTURES[2];r=oracle(f,0x80e0|f.main>>16,0x7fff);self.assertEqual(r[1]['ccr']&0xf00,0xa00);self.assertEqual(r[2]['ccr']&0xf00,0x800)
    def test_wrap(self):
        f=FIXTURES[3];r=oracle(f,0x80e0|f.main>>16,0xffff);self.assertEqual(r[1]['ccr']&0xf00,0x500);self.assertEqual(r[2]['ccr']&0xf00,0x500)
    def test_good(self):
        for f in FIXTURES:
            c=Double(f,0x80e0|f.main>>16);r=execute_loop(c,f,known_mask=0x8eff,epoch='unit');self.assertEqual(r['mainSteps'],16);self.assertEqual(r['finalScratch'],(f.d+4)&65535)
    def test_bad_memory(self):self.bad('memory')
    def test_bad_ccr(self):self.bad('ccr')
    def test_bad_stack(self):self.bad('stack')
    def test_bad_step(self):self.bad('step')
    def test_bad_read(self):self.bad('read')
    def test_bad_suspend(self):self.bad('suspend')
    def bad(self,kind):
        f=FIXTURES[0];c=Double(f,0x80e0|f.main>>16,bad=kind)
        with self.assertRaises(AssertionError):execute_loop(c,f,known_mask=0x8eff,epoch='unit')
    def test_admission(self):
        f=FIXTURES[0];c=Double(f,0x80e0|f.main>>16)
        with self.assertRaises(AssertionError):execute_loop(c,f,known_mask=0x000f,epoch='unit')
        self.assertEqual(c.steps,6)
    def test_budget(self):
        for k in (0,65,True):
            with self.assertRaises(ValueError):oracle(FIXTURES[0],0,0,k)
    def test_bad_scratch(self):
        for k in (-1,0xffff,True):
            with self.assertRaises(ValueError):loop_bytes(k)
if __name__=='__main__':unittest.main()

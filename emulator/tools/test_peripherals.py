#!/usr/bin/env python3
"""Self-test of emulator/peripherals.py against the MC68HC16Z1 GPT and SIM rules it models.

    python3 emulator/tools/test_peripherals.py

Each check drives one module of a bare host (memory, clock, pin levels; no CPU) and compares
with the behaviour the module docstring states: TCNT prescaler, flag clearing, input capture
edges, output compare actions and timing, forced compare, OC5 selection, TOF, the gated pulse
accumulator, interrupt priority and masking, the PIT period and acknowledge, the ADC result
registers and the fixed SYNCR/SPSR reads. Exit status 1 on the first failure.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from peripherals import Peripherals, R, GPT, ADC, QSM, PICR, PITR, PORTC  # noqa: E402


class Host(Peripherals):
    def __init__(self):
        self.mem = bytearray(1 << 20)
        self.clk = 0
        self.pin = {"crank": 0, "cam": 0}
        self.adc_in = {ch: 0x10 + ch for ch in range(8)}
        self.peripherals_reset()

    def adc_value(self, ch):
        return self.adc_in[ch]

    def w16(self, a, v):
        self.mem[a], self.mem[a + 1] = v >> 8, v & 0xFF

    def edge(self, pin, level):
        """What a host does on an input edge at self.clk."""
        self.pa_account(self.clk)
        old, self.pin[pin] = self.pin[pin], level
        if pin == self.GPT_IC_PIN:
            self.gpt_ic_edge(self.clk, level)
        else:
            self.gpt_pai_edge(old, level)

    def run_to(self, t):
        self.oc_scan(self.clk, t)
        self.clk = t
        self.pa_account(t)
        self.sim_advance(t)


def check(cond, what):
    if not cond:
        print("FAIL:", what)
        sys.exit(1)
    print("ok  ", what)


def test_prescaler():
    h = Host()
    for cpr in range(7):
        h.mem[R["TMSK2"]] = cpr
        check(h.tdiv() == 4 << cpr, "TMSK2 CPR %d divides the system clock by %d" % (cpr, 4 << cpr))
    h.mem[R["TMSK2"]] = 0
    check(h.tcnt_at(4 * 0x10003) == 3, "TCNT wraps at 16 bits")
    h.mem[R["TMSK2"]] = 7
    check(h.tcnt_at(10 ** 9) == 0, "CPR 7 (PCLK, not modelled) stops TCNT")
    h.mem[R["TMSK2"]] = 2
    h.clk = 16 * 0x1234 + 5
    check((h.peripheral_read(R["TCNT"]), h.peripheral_read(R["TCNT"] + 1)) == (0x12, 0x34), "TCNT reads high and low byte")
    check(h.peripheral_write(R["TCNT"], 0) and h.tcnt_at(h.clk) == 0x1234, "TCNT ignores writes")


def test_flag_clearing():
    h = Host()
    h.tflg1 = 0x41
    h.peripheral_write(R["TFLG1"], 0x00)
    check(h.tflg1 == 0x41, "writing 0 to a flag that was not read as 1 leaves it set")
    check(h.peripheral_read(R["TFLG1"]) == 0x41, "TFLG1 reads the flags")
    h.tflg1 |= 0x08                               # set after the read
    h.peripheral_write(R["TFLG1"], 0xBF)          # 0 in bit 6 only
    check(h.tflg1 == 0x09, "read-as-1 then write-0 clears only that bit; a flag set after the read stays")
    h.peripheral_read(R["TFLG1"])
    h.peripheral_write(R["TFLG1"], 0xFF)
    check(h.tflg1 == 0x09, "writing 1 clears nothing")
    h.tflg2 = 0x80
    h.peripheral_read(R["TFLG2"])
    h.peripheral_write(R["TFLG2"], 0x00)
    check(h.tflg2 == 0, "TFLG2 follows the same rule")


def test_input_capture():
    h = Host()
    h.mem[R["TMSK2"]] = 0                          # TCNT = clk / 4
    for edge1, rising, falling in ((0, 0, 0), (1, 1, 0), (2, 0, 1), (3, 1, 1)):
        h.peripherals_reset()
        h.mem[R["TCTL2"]] = edge1
        h.clk = 400
        h.edge("crank", 1)
        r = h.tflg1 & 1
        h.peripheral_read(R["TFLG1"])
        h.peripheral_write(R["TFLG1"], 0xFE)
        h.clk = 800
        h.edge("crank", 0)
        f = h.tflg1 & 1
        check((r, f) == (rising, falling), "TCTL2 EDGE1 = %d captures rising %d, falling %d" % (edge1, rising, falling))
    h.peripherals_reset()
    h.mem[R["TCTL2"]] = 0x01 | 0x08                # IC1 rising, IC2 falling
    h.clk = 4 * 0x2345
    h.edge("crank", 1)
    check(h.tic[1] == 0x2345 and h.tflg1 & 3 == 1, "IC1 latches TCNT on its edge; IC2 waits for its own")
    check((h.peripheral_read(R["TIC1"]), h.peripheral_read(R["TIC1"] + 1)) == (0x23, 0x45), "TIC1 reads the capture")
    h.clk += 40
    h.edge("crank", 0)
    check(h.tic[2] == 0x2345 + 10 and h.tflg1 & 3 == 3, "IC2 captures the falling edge of the same pin")
    h.clk += 40
    h.edge("crank", 1)
    check(h.ic1_overruns == 1, "an IC1 edge before the flag is cleared counts as an overrun")
    check(h.peripheral_write(R["TIC1"], 0) and h.tic[1] == 0x2345 + 20, "TIC registers ignore writes")
    h.pin["crank"] = 1
    check(h.peripheral_read(R["PORTGP"]) & 3 == 3, "PORTGP bits 0-1 read the input pin")


def test_output_compare():
    h = Host()
    h.mem[R["TMSK2"]] = 0
    for om_ol, start, end in ((1, 0, 1), (2, 1, 0), (3, 0, 1), (0, 0, 0)):
        h.peripherals_reset()
        h.clk = 0
        h.oc_pins[2] = start
        h.mem[R["TCTL1"]] = om_ol                 # OC2: bits 1-0
        h.w16(R["TOC2"], 100)
        h.run_to(4 * 100 + 3)
        check(h.oc_pins[2] == end and h.tflg1 & 0x10, "TCTL1 OM2/OL2 = %d drives OC2 %d -> %d and sets OC2F" % (om_ol, start, end))
    check(h.oc_log == [] and True, "OC2 with OM/OL = 0 drives nothing")
    h.peripherals_reset()
    h.clk = 0
    h.mem[R["TCTL1"]] = 3
    h.w16(R["TOC2"], 100)
    h.run_to(4 * 99)
    check(not h.tflg1 & 0x10, "no match before TCNT reaches TOC2")
    h.run_to(4 * 200)
    check(h.oc_log == [(400, 2, 1, 2)], "the action is stamped at the clock of the match")
    check(h.next_oc_clk() > h.clk, "the next compare clock lies ahead")
    h.peripherals_reset()
    h.clk = 0
    h.mem[R["OC1M"]], h.mem[R["OC1D"]] = 0x18, 0x10   # OC1 drives OC1 (bit 3) low, OC2 (bit 4) high
    h.oc_pins[1] = 1
    h.w16(R["TOC1"], 50)
    h.run_to(4 * 60)
    check(h.oc_pins[1] == 0 and h.oc_pins[2] == 1 and h.tflg1 & 0x08, "OC1 drives the OC1M pins to the OC1D levels")
    h.peripherals_reset()
    h.mem[R["TCTL1"]] = 3 << 2                     # OC3 set
    h.peripheral_write(R["CFORC"], 0x20)          # FOC3
    check(h.oc_pins[3] == 1 and not h.tflg1 & 0x20, "CFORC forces the action without the flag")
    h.peripherals_reset()
    h.clk = 0
    h.mem[R["TCTL1"]] = 3 << 6                     # OC5 set
    h.w16(R["TI4O5"], 30)
    h.mem[R["PACTL"]] = 0x04                       # I4/O5 = 1: IC4, no compare
    h.run_to(4 * 40)
    check(h.oc_pins[5] == 0 and not h.tflg1 & 0x80, "TI4O5 is no compare while PACTL I4/O5 = 1")
    h.clk = 0
    h.mem[R["PACTL"]] = 0
    h.run_to(4 * 40)
    check(h.oc_pins[5] == 1 and h.tflg1 & 0x80, "OC5 compares while I4/O5 = 0")
    h.peripherals_reset()
    h.clk = 4 * 0xFFF0
    h.run_to(4 * 0x10010)
    check(h.tflg2 & 0x80, "TOF when TCNT wraps")


def test_pulse_accumulator():
    h = Host()
    h.mem[R["TMSK2"]] = 0
    h.peripheral_write(R["PACTL"], 0x60)          # PAEN, PAMOD (gated), PEDGE 0: active high, clock /512
    h.clk = 0
    h.edge("cam", 1)
    h.run_to(512 * 10)
    check(h.peripheral_read(R["PACNT"]) == 10, "gated mode counts system clock / 512 while PAI is high")
    h.edge("cam", 0)
    check(h.tflg2 & 0x10, "PAIF on the trailing edge of the gated period")
    h.run_to(512 * 20)
    check(h.peripheral_read(R["PACNT"]) == 10, "no count while PAI is low")
    check(h.peripheral_read(R["PACTL"]) & 0x80 == 0, "PACTL bit 7 reads the PAI pin")
    h.peripheral_write(R["PACNT"], 0xFE)
    h.edge("cam", 1)
    h.run_to(512 * 23)
    check(h.pacnt == 1 and h.tflg2 & 0x20, "PAOVF when PACNT overflows")
    h.peripheral_write(R["PACTL"], 0xFF)
    check(h.mem[R["PACTL"]] == 0x77, "PACTL stores bits 0-2 and 4-6 only")


def test_priority():
    h = Host()
    h.mem[R["ICR"]] = 0xB3
    h.mem[R["TMSK1"]] = 0xFF
    h.mem[R["TMSK2"]] = 0xB0
    h.tflg1, h.tflg2 = 0x06, 0xB0
    check(h.peripheral_pending(0) == (0x40, 3), "PAIF is taken first (ICR PAB = $B)")
    h.tflg2 = 0xA0
    check(h.peripheral_pending(0) == (0x42, 3), "then IC1 ... OC5 by bit: IC2 before IC3")
    h.tflg1 = 0
    check(h.peripheral_pending(0) == (0x49, 3), "TOF before PAOVF")
    h.tflg2 = 0x20
    check(h.peripheral_pending(0) == (0x4A, 3), "PAOVF")
    check(h.peripheral_pending(3) is None, "nothing above IP = ICR level")
    h.mem[R["TMSK2"]] = 0
    check(h.peripheral_pending(0) is None, "TMSK2 masks the TFLG2 flags")
    h.mem[R["ICR"]] = 0xB0
    h.tflg1 = 1
    check(h.peripheral_pending(2) == (0x41, 3), "ICR level 0 is taken as 3 (model limit: hardware takes none)")


def test_pit():
    h = Host()
    check(h.pit_period() is None, "PIT off while PITM and PICR are zero")
    h.peripheral_write(PICR, 0x03)                # level 3
    h.peripheral_write(PICR + 1, 0x38)            # vector
    h.peripheral_write(PITR, 0x00)
    h.peripheral_write(PITR + 1, 0x10)            # PITM 16, no prescaler
    per = 16 * 4 * 512
    check(h.pit_period() == per and h.pit_next == per, "period PITM x 4 reference clocks (system clock / 512)")
    h.peripheral_write(PITR, 0x01)                # PTP: x 512
    check(h.pit_period() == per * 512, "PTP multiplies the period by 512")
    h.peripheral_write(PITR, 0x00)
    h.run_to(per - 1)
    check(not h.pit_flag, "no tick before the period")
    h.run_to(3 * per + 7)
    check(h.pit_flag and h.pit_next == 4 * per, "a tick, and the next one on the period grid")
    check(h.peripheral_pending(3) is None, "the PIT waits while IP >= its level")
    check(h.peripheral_pending(2) == (0x38, 3) and not h.pit_flag, "taken at its level with its vector, which acknowledges it")


def test_adc_qsm_sim():
    h = Host()
    check((h.peripheral_read(ADC + 0x0E), h.peripheral_read(ADC + 0x0F)) == (0x80, 0xFF), "ADSTAT reads a finished sequence")
    check((h.peripheral_read(ADC + 0x10 + 2 * 3), h.peripheral_read(ADC + 0x11 + 2 * 3)) == (0, 0x13),
          "right-justified result 3 in the low byte")
    check((h.peripheral_read(ADC + 0x20 + 2 * 5), h.peripheral_read(ADC + 0x21 + 2 * 5)) == (0x15, 0),
          "left-justified result 5 in the high byte")
    check(h.peripheral_read(ADC + 0x30 + 2 * 1) == 0x11, "the second left-justified bank repeats channels 0-7")
    h.mem[PORTC] = 0xFD
    check(h.peripheral_write(ADC + 0x0D, 0x22) is False and h.adc_sel == 5, "ADCTL1 low latches port C bits 0-2; the byte is stored by the host")
    check(h.peripheral_read(QSM + 0x1F) == 0x80, "SPSR reads SPIF")
    h.mem[0xFFA05] = 0x01
    check(h.peripheral_read(0xFFA05) == 0x09, "SYNCR low reads SLOCK set")
    check(h.peripheral_read(GPT + 0x06) is None and h.peripheral_write(GPT + 0x06, 1) is False,
          "other register bytes read and write as plain memory")


if __name__ == "__main__":
    for f in (test_prescaler, test_flag_clearing, test_input_capture, test_output_compare,
              test_pulse_accumulator, test_priority, test_pit, test_adc_qsm_sim):
        f()
    print("emulator/peripherals.py: all checks passed")

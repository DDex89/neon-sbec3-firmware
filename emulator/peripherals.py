"""On-chip modules of the MC68HC16Z1 as the SBEC3 firmware uses them: GPT, SIM (SYNCR, PIT), ADC, QSM.

Mixins for a CPU16 model (tools/cpu16sim.CPU, tools/cpu16frames.RawFrameCPU) that keeps the 1 MiB
address space in ``self.mem`` (bytearray) and the system clock count in ``self.clk``. The models
were written in tools/crank_cam_fixture.py (Bench) and moved here unchanged on 2026-12-28; Bench
now uses them, and their results are byte-identical to before (emulator/MODULES.md).

A host class::

    class Host(Peripherals, RawFrameCPU):
        GPT_IC_PIN, GPT_PAI_PIN = "crank", "cam"      # names in self.pin (the defaults)
        def __init__(self, image):
            super().__init__(image, 0x1000)
            self.pin = {"crank": 0, "cam": 0}
            self.clk = 0
            self.peripherals_reset()
        def adc_value(self, ch):                       # 8-bit input of ADC channel ch
            return 0x80
        def rb(self, a):
            v = self.peripheral_read(a & 0xFFFFF) if a & 0xFFFFF >= 0xFF000 else None
            return super().rb(a) if v is None else v
        def wb(self, a, v):
            if a & 0xFFFFF < 0xFF000 or not self.peripheral_write(a & 0xFFFFF, v & 0xFF):
                super().wb(a, v)

and advances time with ``oc_scan(t_prev, t_now)`` (output compares and TOF), ``pa_account(t)``
(pulse accumulator) and ``sim_advance(t)`` (PIT), in that order, and takes interrupts from
``peripheral_pending(ip)``. Input edges go through ``gpt_ic_edge`` and ``gpt_pai_edge``.

What is modelled (GPT and SIM: MC68HC16Z1 user's manual, GPT reference manual; ADC and QSM only as
far as the SBEC3 code reads them):

GPT  TCNT from the system clock with the TMSK2 prescaler (CPR 0-6: /4 ... /256; CPR 7, PCLK,
     stops it); IC1 and IC2 capture on the edges TCTL2 selects, both from one input pin; TIC3 is
     kept but never captures; OC1-OC4 and OC5 (PACTL I4/O5 = 0) set their TFLG1 flag when TCNT
     passes the compare value and drive the pins TCTL1 or OC1M/OC1D select; CFORC forces the
     action without a flag; TOF on wrap; the pulse accumulator in gated mode (PAEN and PAMOD) with
     the system clock /512 or the TCNT clock, PAOVF, and PAIF on the trailing edge of the gated
     period; TFLG1/TFLG2 bits clear when read as 1 and then written 0; PORTGP reads the input
     pin on bits 0-1, and with ``gpt_portgp_reads_oc`` the levels of active OC3/OC4 outputs;
     interrupts at the ICR level, PAIF first (ICR PAB = $B), then IC1 ... OC5, TOF, PAOVF.
     Not modelled: IC3/IC4, PWM, the PCLK pin, write protection of TMSK2 bits. ICR level 0 is
     taken as level 3 (the hardware takes no GPT interrupt at level 0; the SBEC3 Reset sets 3).
SIM  SYNCR reads SLOCK set (the synthesizer is locked); PIT period PITM x 4 (x 512 with PTP)
     cycles of the reference clock (system clock / 512), at the PICR level and vector.
ADC  ADCTL1/ADSTAT read as a finished sequence ($80 / $FF), result registers right justified
     ($FF710-$FF71F, low byte) and left justified ($FF720-$FF73F, high byte), 8 bits from
     ``adc_value(ch)``; a write to ADCTL1's low byte latches the external multiplexer select
     (port C bits 0-2) in ``adc_sel``.
QSM  SPSR reads SPIF set ($80): a queued transfer has finished.

Timing of the CPU itself (instruction clocks, interrupt entry) stays with the host.
"""

GPT, ADC, QSM, SIM = 0xFF900, 0xFF700, 0xFFC00, 0xFFA00
R = dict(PORTGP=GPT + 0x07, OC1M=GPT + 0x08, OC1D=GPT + 0x09, TCNT=GPT + 0x0A, PACTL=GPT + 0x0C,
         PACNT=GPT + 0x0D, TIC1=GPT + 0x0E, TIC2=GPT + 0x10, TIC3=GPT + 0x12, TOC1=GPT + 0x14,
         TOC2=GPT + 0x16, TOC3=GPT + 0x18, TOC4=GPT + 0x1A, TI4O5=GPT + 0x1C, TCTL1=GPT + 0x1E,
         TCTL2=GPT + 0x1F, TMSK1=GPT + 0x20, TMSK2=GPT + 0x21, TFLG1=GPT + 0x22, TFLG2=GPT + 0x23,
         CFORC=GPT + 0x24, ICR=GPT + 0x04)
SYNCR_LO, PICR, PITR = SIM + 0x05, SIM + 0x22, SIM + 0x24
ADCTL1_LO, ADSTAT_HI, ADSTAT_LO = ADC + 0x0D, ADC + 0x0E, ADC + 0x0F
PORTC = SIM + 0x41
SPSR = QSM + 0x1F


class Gpt:
    """General-purpose timer. Host attributes: mem, clk, pin (input levels by name)."""
    GPT_IC_PIN = "crank"          # drives IC1, IC2 and PORTGP bits 0-1
    GPT_PAI_PIN = "cam"           # drives PAI (pulse accumulator input)
    gpt_portgp_reads_oc = False   # PORTGP bits 5-6 read the active OC3/OC4 output levels

    def gpt_reset(self):
        self.tflg1 = self.tflg2 = 0
        self.tflg_read = [0, 0]                    # TFLG1/TFLG2 bits read as 1 since the last write
        self.tic = {1: 0, 2: 0, 3: 0}
        self.pacnt, self.pa_t = 0, 0
        self.oc_pins = {n: 0 for n in range(1, 6)}
        self.oc_log = []
        self.ic1_set_t, self.ic1_overruns = None, 0

    # ----- time
    def tdiv(self):
        cpr = self.mem[R["TMSK2"]] & 7
        return 4 << cpr if cpr < 7 else 1 << 30

    def tcnt_at(self, clk):
        return (clk // self.tdiv()) & 0xFFFF

    def pa_account(self, t1):
        pactl = self.mem[R["PACTL"]]
        t0, self.pa_t = self.pa_t, t1
        if not pactl & 0x40 or not pactl & 0x20:
            return
        active = 0 if pactl & 0x10 else 1
        if self.pin[self.GPT_PAI_PIN] != active:
            return
        div = {0: 512, 1: self.tdiv()}.get(pactl & 3)
        if div is None:
            return
        n = t1 // div - t0 // div
        if n > 0:
            v = self.pacnt + n
            if v > 0xFF:
                self.tflg2 |= 0x20                 # PAOVF
            self.pacnt = v & 0xFF

    # ----- inputs (the host has already updated self.pin and called pa_account(t))
    def gpt_ic_edge(self, t, nl):
        """Edge on the IC1/IC2 pin, new level nl, at clock t."""
        tc = self.tcnt_at(t)
        e1 = self.mem[R["TCTL2"]] & 3
        if (e1 == 1 and nl) or (e1 == 2 and not nl) or e1 == 3:
            self.tic[1] = tc
            if self.tflg1 & 0x01:
                self.ic1_overruns += 1             # previous IC1 edge not yet serviced
            else:
                self.ic1_set_t = t
            self.tflg1 |= 0x01
        e2 = (self.mem[R["TCTL2"]] >> 2) & 3
        if (e2 == 1 and nl) or (e2 == 2 and not nl) or e2 == 3:
            self.tic[2] = tc
            self.tflg1 |= 0x02

    def gpt_pai_edge(self, old, nl):
        """Edge on PAI from level old to nl."""
        pactl = self.mem[R["PACTL"]]
        if pactl & 0x40 and pactl & 0x20:
            active = 0 if pactl & 0x10 else 1
            if old == active and nl != active:
                self.tflg2 |= 0x10                 # PAIF: trailing edge of the gated period

    # ----- outputs
    def oc_action(self, ch, t):
        if ch == 1:
            # GPT RM: OC1M/OC1D bit 3 = OC1, 4 = OC2, 5 = OC3, 6 = OC4, 7 = IC4/OC5
            m, d = self.mem[R["OC1M"]], self.mem[R["OC1D"]]
            for n in range(1, 6):
                if m & (1 << (n + 2)):
                    self.set_oc_pin(n, (d >> (n + 2)) & 1, t, 1)
            return
        sh = {2: 0, 3: 2, 4: 4, 5: 6}[ch]
        act = (self.mem[R["TCTL1"]] >> sh) & 3
        if act == 1:
            self.set_oc_pin(ch, self.oc_pins[ch] ^ 1, t, ch)
        elif act >= 2:
            self.set_oc_pin(ch, act & 1, t, ch)

    def set_oc_pin(self, pin, v, t, src):
        if self.oc_pins[pin] != v:
            self.oc_pins[pin] = v
            self.oc_log.append((t, pin, v, src))

    def oc_scan(self, t_prev, t_now):
        a, b = self.tcnt_at(t_prev), self.tcnt_at(t_now)
        if a == b:
            return
        span = (b - a) & 0xFFFF
        div = self.tdiv()
        base = t_prev - t_prev % div
        for ch, reg, bit in ((1, "TOC1", 0x08), (2, "TOC2", 0x10), (3, "TOC3", 0x20), (4, "TOC4", 0x40)):
            toc = (self.mem[R[reg]] << 8) | self.mem[R[reg] + 1]
            d = (toc - a) & 0xFFFF
            if 0 < d <= span:
                self.tflg1 |= bit
                self.oc_action(ch, base + d * div)
        if not self.mem[R["PACTL"]] & 0x04:     # I4/O5 = 0: OC5
            toc = (self.mem[R["TI4O5"]] << 8) | self.mem[R["TI4O5"] + 1]
            d = (toc - a) & 0xFFFF
            if 0 < d <= span:
                self.tflg1 |= 0x80
                self.oc_action(5, base + d * div)
        if b < a:
            self.tflg2 |= 0x80                     # TOF

    def next_oc_clk(self):
        """Clock of the next output compare match (OC1-OC4, and OC5 when I4/O5 = 0)."""
        a = self.tcnt_at(self.clk)
        best = 1 << 62
        regs = [("TOC1", 0x08), ("TOC2", 0x10), ("TOC3", 0x20), ("TOC4", 0x40)]
        if not self.mem[R["PACTL"]] & 0x04:
            regs.append(("TI4O5", 0x80))
        for reg, bit in regs:
            toc = (self.mem[R[reg]] << 8) | self.mem[R[reg] + 1]
            d = (toc - a) & 0xFFFF or 0x10000
            base = self.clk - self.clk % self.tdiv()
            best = min(best, base + d * self.tdiv())
        return best

    # ----- registers
    def gpt_read(self, a):
        """Value of GPT register byte a, or None when it reads as plain memory."""
        if a in (R["TCNT"], R["TCNT"] + 1):
            v = self.tcnt_at(self.clk)
            return v >> 8 if a == R["TCNT"] else v & 0xFF
        if a == R["PORTGP"]:
            pins = (self.mem[a] & 0xFC) | (self.pin[self.GPT_IC_PIN] * 3)
            if self.gpt_portgp_reads_oc:
                # GPT UM §11.6: PORTGP reads the pin, including active OC outputs.
                # With timer control disabled the PORTGP data latch drives the output.
                control = self.mem[R["TCTL1"]]
                for channel, shift, mask in ((3, 2, 0x20), (4, 4, 0x40)):
                    if self.mem[GPT + 6] & mask and (control >> shift & 3 or self.mem[R["OC1M"]] & mask):
                        pins = pins & ~mask | self.oc_pins[channel] * mask
            return pins
        if a == R["PACTL"]:
            return (self.mem[a] & 0x77) | (0x80 if self.pin[self.GPT_PAI_PIN] else 0)
        if a == R["PACNT"]:
            self.pa_account(self.clk)
            return self.pacnt
        for k in (1, 2, 3):
            ra = R["TIC%d" % k]
            if a in (ra, ra + 1):
                return self.tic[k] >> 8 if a == ra else self.tic[k] & 0xFF
        # GPT RM / EB265: a flag clears when it was read as 1 and is then written 0; remember the
        # bits read as 1 since the last write of the register.
        if a == R["TFLG1"]:
            self.tflg_read[0] |= self.tflg1
            return self.tflg1
        if a == R["TFLG2"]:
            self.tflg_read[1] |= self.tflg2
            return self.tflg2
        return None

    def gpt_write(self, a, v):
        """Write byte v to GPT register a; False when it is a plain memory write."""
        if a == R["TFLG1"]:
            self.tflg1 &= ~(self.tflg_read[0] & ~v) & 0xFF
            self.tflg_read[0] = 0
            return True
        if a == R["TFLG2"]:
            self.tflg2 &= ~(self.tflg_read[1] & ~v) & 0xFF
            self.tflg_read[1] = 0
            return True
        if a == R["PACTL"]:
            self.pa_account(self.clk)
            self.mem[a] = v & 0x77
            return True
        if a == R["PACNT"]:
            self.pa_account(self.clk)
            self.pacnt = v
            return True
        if a in (R["TCNT"], R["TCNT"] + 1) or R["TIC1"] <= a < R["TOC1"]:
            return True                            # read-only
        if a == R["CFORC"]:                        # GPT RM: FOC1 bit 3 ... FOC4 bit 6, FOC5 bit 7
            for n in range(1, 6):
                if v & (1 << (n + 2)):
                    self.oc_action(n, self.clk)
            return True
        return False

    def gpt_pending(self, ip):
        """Highest GPT interrupt above IP: (vector, level) or None. Level from ICR (0 taken as 3);
        PAIF first (ICR PAB = $B), then IC1 ... OC5, TOF, PAOVF."""
        glev = (self.mem[R["ICR"]] >> 0) & 0x07 or 3
        if glev > ip:
            t1, t2 = self.tflg1 & self.mem[R["TMSK1"]], self.tflg2 & self.mem[R["TMSK2"]]
            if t2 & 0x10:
                return 0x40, glev                  # PAIF, moved to the top by ICR PAB = $B
            for bit, vec in ((0x01, 0x41), (0x02, 0x42), (0x04, 0x43), (0x08, 0x44), (0x10, 0x45),
                             (0x20, 0x46), (0x40, 0x47), (0x80, 0x48)):
                if t1 & bit:
                    return vec, glev
            if t2 & 0x80:
                return 0x49, glev
            if t2 & 0x20:
                return 0x4A, glev
        return None


class Sim:
    """System integration module: SYNCR lock and the periodic interrupt timer."""

    def sim_reset(self):
        self.pit_next = None              # next PIT tick (clock) once PITR/PICR enable it
        self.pit_flag = False

    def pit_period(self):
        """SIM periodic timer: PITM x 4 (x 512 with PTP) cycles of the reference clock, in system
        clocks; the reference is the system clock / 512 (SYNCR $7F80), whatever the system clock
        is. None while PITM or the PICR level is zero."""
        pitr = (self.mem[PITR] << 8) | self.mem[PITR + 1]
        if not pitr & 0xFF or not self.mem[PICR] & 0x07:
            return None
        return (pitr & 0xFF) * 4 * (512 if pitr & 0x100 else 1) * 512

    def sim_advance(self, new):
        if self.pit_next is not None and new >= self.pit_next:
            self.pit_flag = True
            per = self.pit_period()
            self.pit_next = None if per is None else self.pit_next + per * ((new - self.pit_next) // per + 1)

    def sim_read(self, a):
        if a == SYNCR_LO:                          # SYNCR low byte: SLOCK, synthesizer locked
            return self.mem[a] | 0x08
        return None

    def sim_write(self, a, v):
        if PICR <= a <= PITR + 1:                  # PICR/PITR: (re)start the periodic timer
            self.mem[a] = v
            per = self.pit_period()
            self.pit_next = None if per is None else self.clk + per
            return True
        return False

    def sim_pending(self, ip):
        """PIT interrupt above IP: (vector, level) or None; taking it acknowledges the tick."""
        if self.pit_flag and (self.mem[PICR] & 7) > ip:
            self.pit_flag = False                  # acknowledged
            return self.mem[PICR + 1], self.mem[PICR] & 7
        return None


class Adc:
    """Analog-to-digital converter, read as a finished conversion sequence. The host supplies
    adc_value(ch), the 8-bit result of channel ch."""

    def adc_value(self, ch):
        raise NotImplementedError("the host supplies adc_value(ch)")

    def adc_read(self, a):
        if a == ADSTAT_HI:
            return 0x80
        if a == ADSTAT_LO:
            return 0xFF
        if ADC + 0x10 <= a < ADC + 0x40:
            ch = (a - ADC - 0x10) // 2 % 8
            v = self.adc_value(ch)
            if a < ADC + 0x20:                     # right justified (the code reads the low byte)
                return v if a & 1 else 0
            return 0 if a & 1 else v               # left justified
        return None

    def adc_write(self, a, v):
        if a == ADCTL1_LO:                         # ADCTL1 low: a conversion sequence starts
            self.adc_sel = self.mem[PORTC] & 7     # external multiplexer select, port C bits 0-2
        return False                               # the register byte is stored as written


class Qsm:
    """Queued serial module: only SPSR, read as a finished queued transfer."""

    def qsm_read(self, a):
        if a == SPSR:
            return 0x80
        return None


class Peripherals(Gpt, Sim, Adc, Qsm):
    """All four modules. Addresses of the modules do not overlap."""

    def peripherals_reset(self):
        self.gpt_reset()
        self.sim_reset()

    def peripheral_read(self, a):
        """Value of register byte a (20-bit address), or None when it reads as plain memory."""
        for f in (self.gpt_read, self.adc_read, self.qsm_read, self.sim_read):
            v = f(a)
            if v is not None:
                return v
        return None

    def peripheral_write(self, a, v):
        """Write register byte a; False when the host stores v as plain memory."""
        return self.gpt_write(a, v) or self.sim_write(a, v) or self.adc_write(a, v)

    def peripheral_pending(self, ip):
        """Highest interrupt above IP: GPT at its ICR level first, then the PIT."""
        return self.gpt_pending(ip) or self.sim_pending(ip)

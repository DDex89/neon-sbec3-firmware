"""Independent synthetic ADC model. No device, ROM or register interfaces."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Scan:
    channels: tuple
    bits: int
    sts: int
    continuous: bool = False


class ADC:
    def __init__(self, prs, phase=0):
        self.divisor = 2 * (prs + 1)
        if not 1 <= prs <= 31 or not 0 <= phase < self.divisor:
            raise ValueError('divider configuration')
        self.phase = phase
        self.clock = 0
        self.results = [None] * 8
        self.flags = 0
        self.done = False
        self.scan = None
        self.index = self.age = 0
        self.held = None

    def start(self, scan):
        if len(scan.channels) not in (4, 8) or scan.bits not in (8, 10) or scan.sts not in (2, 4, 8, 16):
            raise ValueError('scan configuration')
        self.scan = scan
        self.flags = self.index = self.age = 0
        self.done = False
        self.held = None

    def stop(self):
        self.scan = None
        self.held = None

    def advance(self, cycles, source):
        if cycles < 0:
            raise ValueError('negative duration')
        target = self.clock + cycles
        while self.clock + self.divisor - self.phase <= target:
            self.clock += self.divisor - self.phase
            self.phase = 0
            s = self.scan
            if s is None:
                continue
            self.age += 1
            if self.age == 4 + s.sts:
                self.held = source(s.channels[self.index], self.clock)
                if not 0 <= self.held < 2 ** s.bits:
                    raise ValueError('input code')
            if self.age == 4 + s.sts + s.bits + 2:
                self.results[self.index] = (self.held, s.bits)
                self.flags |= 1 << self.index
                self.age = 0
                self.held = None
                self.index += 1
                if self.index == len(s.channels):
                    self.done = True
                    if s.continuous:
                        self.index = 0
                    else:
                        self.stop()
        self.phase += target - self.clock
        self.clock = target

    def read(self, slot, fmt='right'):
        self.flags &= ~(1 << slot)
        item = self.results[slot]
        if item is None:
            return None
        code, bits = item
        if fmt == 'right':
            return code
        if fmt == 'unsigned_left':
            return code << (16 - bits)
        if fmt == 'signed_left':
            return (code << (16 - bits)) ^ 32768
        raise ValueError('format')

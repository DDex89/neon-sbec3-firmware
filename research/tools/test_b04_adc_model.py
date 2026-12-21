"""Compare synthetic Python ADC with independent nominal event arithmetic."""
import itertools
import json
from b04_adc_model import ADC, Scan


def run():
    counts = {}
    histories = conversions = cycles = 0

    def ck(name, good):
        if not good:
            raise AssertionError(name)
        counts[name] = counts.get(name, 0) + 1

    for prs, phase_kind, bits, sts, n, continuous in itertools.product(
            (3, 7, 15), (0, 1, 2), (8, 10), (2, 4, 8, 16), (4, 8), (False, True)):
        d = 2 * (prs + 1)
        phase = (0, 1, d - 1)[phase_kind]
        period = 4 + sts + bits + 2
        cfg = Scan(tuple(range(n)), bits, sts, continuous)
        def source(ch, t):
            return (t * 7 + ch * 31) % (2 ** bits)
        a, b = ADC(prs, phase), ADC(prs, phase)
        a.start(cfg)
        b.start(cfg)
        expected = [None] * 8
        for k in range(n * (2 if continuous else 1)):
            slot = k % n
            sample_at = (k * period + 4 + sts) * d - phase
            finish = (k + 1) * period * d - phase
            old = expected.copy()
            a.advance(finish - a.clock - 1, source)
            ck('before_publication', a.results == old)
            a.advance(1, source)
            while b.clock < finish:
                b.advance(min(7, finish - b.clock), source)
            code = source(slot, sample_at)
            expected[slot] = (code, bits)
            ck('event_oracle', a.results == expected)
            ck('chunk_invariance', vars(a) == vars(b))
            ck('completion', a.done == (k >= n - 1))
            ck('format', a.read(slot, 'signed_left') == ((code - 2 ** (bits - 1)) * 2 ** (16 - bits)) % 65536)
            b.read(slot, 'signed_left')
            ck('read_retention', a.results == expected and not a.flags & (1 << slot))
            conversions += 1
        ck('run_state', (a.scan is not None) == continuous)
        a.stop()
        a.advance(3 * period * d, source)
        ck('idle_preservation', a.results == expected)
        cycles += a.clock
        histories += 1
    return dict(histories=histories, conversions=conversions, cycles=cycles,
                assertions=sum(counts.values()), counts=counts)


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True))

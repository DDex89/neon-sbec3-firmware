"""Synthetic timestamped sensor events; independent of ECU or hardware interfaces."""
from bisect import bisect_right
from itertools import product
import json
from b04_adc_model import ADC, Scan


def run():
    counts = {}
    def ck(name, ok):
        if not ok:
            raise AssertionError(name)
        counts[name] = counts.get(name, 0) + 1

    histories = samples = elapsed = 0
    for prs, phase_kind, bits, sts, length, continuous, offset in product(
            (3, 7, 15), (0, 1, 2), (8, 10), (2, 4, 8, 16), (4, 8), (False, True), (-1, 0, 1)):
        d = 2 * (prs + 1)
        phase = (0, 1, d - 1)[phase_kind]
        idle = d + 3
        start_phase = (phase + idle) % d
        period = 4 + sts + bits + 2
        n = length * (2 if continuous else 1)
        times = [idle + (k * period + 4 + sts) * d - start_phase for k in range(n)]
        ends = [idle + (k + 1) * period * d - start_phase for k in range(n)]
        events = [[] for _ in range(8)]
        codes = [[] for _ in range(8)]
        for k, at in enumerate(times):
            ch = k % length
            events[ch].append(at + offset)
            codes[ch].append((k * 53 + 73) % (2 ** bits))
        logs = [[], []]
        def source(which):
            def get(ch, t):
                i = bisect_right(events[ch], t) - 1
                value = codes[ch][i] if i >= 0 else 19
                logs[which].append((ch, t, value))
                return value
            return get
        a, b = ADC(prs, phase), ADC(prs, phase)
        a.advance(idle, source(0))
        b.advance(idle, source(1))
        ck('idle_no_sampling', not logs[0] and not logs[1])
        ck('start_phase', a.phase == b.phase == start_phase)
        config = Scan(tuple(range(length)), bits, sts, continuous)
        a.start(config)
        b.start(config)
        expected = [None] * 8
        for k, end in enumerate(ends):
            ch = k % length
            old = expected.copy()
            a.advance(end - a.clock - 1, source(0))
            ck('no_early_publication', a.results == old)
            a.advance(1, source(0))
            while b.clock < end:
                b.advance(min(11, end - b.clock), source(1))
            prev = k - length
            value = codes[ch][k // length] if offset <= 0 else ((prev * 53 + 73) % (2 ** bits) if prev >= 0 else 19)
            expected[ch] = (value, bits)
            ck('sample_timestamp_and_value', logs[0][-1] == (ch, times[k], value))
            ck('publication_oracle', a.results == expected)
            ck('callback_history_equivalence', logs[0] == logs[1])
            ck('clock_and_state_equivalence', vars(a) == vars(b))
            samples += 1
        ck('sample_count', len(logs[0]) == n)
        ck('completion', a.done and (a.scan is not None) == continuous)
        histories += 1
        elapsed += a.clock
    return dict(histories=histories, samples=samples, elapsed=elapsed,
                assertions=sum(counts.values()), counts=counts)


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True))

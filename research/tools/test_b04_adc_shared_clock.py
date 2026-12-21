"""Nominal shared-clock smoke: synthetic inputs, no ROM execution or hardware I/O."""
import itertools
import json
import sys
from pathlib import Path
from b04_adc_model import ADC, Scan

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
from crank_cam_fixture import Bench, ADC_DIRECT


def run():
    counts = {}
    histories = conversions = cycles = 0

    def check(name, condition):
        if not condition:
            raise AssertionError(name)
        counts[name] = counts.get(name, 0) + 1

    for prs, sts, length, continuous, offset in itertools.product(
            (3, 7, 15), (2, 16), (4, 8), (False, True), (-1, 0, 1)):
        d = 2 * (prs + 1)
        period = 4 + sts + 10
        n = length * (2 if continuous else 1)
        config = Scan(tuple(range(length)), 8, sts, continuous)
        bench = Bench(bytes(262144), {}, {'cam': 0, 'crank': 0}, [], None, 0,
                      dict.fromkeys(ADC_DIRECT, 19), 16780000)
        adc = ADC(prs)
        events = [((k * period + 4 + sts) * d + offset, k % length,
                   (73 + 53 * k) % 256) for k in range(n)]
        cursor = 0
        log = []

        def source(ch, t):
            nonlocal cursor
            while cursor < n and events[cursor][0] <= t:
                when, channel, value = events[cursor]
                bench.advance(when - bench.clk)
                bench.adc_in[ADC_DIRECT[channel]] = value
                cursor += 1
            bench.advance(t - bench.clk)
            value = bench.adc_value(ch)
            log.append((ch, bench.clk, value))
            return value

        def advance_to(t):
            nonlocal cursor
            adc.advance(t - adc.clock, source)
            while cursor < n and events[cursor][0] <= t:
                when, channel, value = events[cursor]
                bench.advance(when - bench.clk)
                bench.adc_in[ADC_DIRECT[channel]] = value
                cursor += 1
            bench.advance(t - bench.clk)
            check('common_clock', adc.clock == bench.clk == t)

        adc.start(config)
        expected = [None] * 8
        for k in range(n):
            ch = k % length
            end = (k + 1) * period * d
            at = (k * period + 4 + sts) * d
            advance_to(end - 1)
            check('no_early_publication', adc.results == expected)
            advance_to(end)
            value = (73 + 53 * k) % 256 if offset <= 0 else (
                (73 + 53 * (k - length)) % 256 if k >= length else 19)
            expected[ch] = (value, 8)
            check('sample_time_value', log[-1] == (ch, at, value))
            check('published_result', adc.results == expected)
            check('sequence_state', adc.done == (k >= length - 1))
            conversions += 1
        check('all_events', cursor == n and len(log) == n)
        check('run_state', (adc.scan is not None) == continuous)
        cycles += adc.clock
        histories += 1
    return dict(histories=histories, conversions=conversions, cycles=cycles,
                assertions=sum(counts.values()), counts=counts)


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True))

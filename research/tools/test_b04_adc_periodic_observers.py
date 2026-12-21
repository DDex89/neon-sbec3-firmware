"""Synthetic shared-clock periodic observers, not GPT/PIT or firmware execution."""
from itertools import product
from pathlib import Path
import json
import sys
from b04_adc_model import ADC, Scan

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
from crank_cam_fixture import Bench, ADC_DIRECT


def run():
    counts = {}
    totals = dict(histories=0, conversions=0, observer_events=0, coincident_events=0, cycles=0)

    def check(name, condition):
        if not condition:
            raise AssertionError(name)
        counts[name] = counts.get(name, 0) + 1

    for prs, sts, n, repeat, alignment in product((3, 7, 15), (2, 16), (4, 8), (False, True), (0, 1, 2)):
        d = 2 * (prs + 1)
        period = (4 + sts + 10) * d
        conversions = n * (2 if repeat else 1)
        horizon = conversions * period
        # Abstract observer schedules, deliberately not hardware timer parameters.
        periods = (period // 2, period + 3)
        offsets = (alignment, 0)
        schedules = [list(range(p + o, horizon + 1, p)) for p, o in zip(periods, offsets)]
        completions = set(range(period, horizon + 1, period))
        checkpoints = sorted(completions.union(*map(set, schedules)))
        bench = Bench(bytes(262144), {}, {'cam': 0, 'crank': 0}, [], None, 0,
                      dict.fromkeys(ADC_DIRECT, 19), 16780000)
        adc = ADC(prs)
        adc.start(Scan(tuple(range(n)), 8, sts, repeat))
        events = [[], []]
        samples = []

        def source(ch, t):
            bench.advance(t - bench.clk)
            value = (t + 29 * ch) % 256
            bench.adc_in[ADC_DIRECT[ch]] = value
            samples.append((ch, bench.clk, value))
            return bench.adc_value(ch)

        for t in checkpoints:
            adc.advance(t - adc.clock, source)
            bench.advance(t - bench.clk)
            check('shared_clock', adc.clock == bench.clk == t)
            completed = t // period
            expected = [None] * 8
            for k in range(completed):
                at = k * period + (4 + sts) * d
                ch = k % n
                expected[ch] = ((at + 29 * ch) % 256, 8)
            check('result_at_checkpoint', adc.results == expected)
            check('sequence_completion', adc.done == (completed >= n))
            for i, schedule in enumerate(schedules):
                if t in schedule:
                    events[i].append(t)
                    totals['observer_events'] += 1
                    totals['coincident_events'] += int(t in completions)
                    check('observer_snapshot', adc.results == expected)
        check('observer_a_schedule', events[0] == schedules[0])
        check('observer_b_schedule', events[1] == schedules[1])
        check('sample_history', samples == [(k % n, k * period + (4 + sts) * d,
              (k * period + (4 + sts) * d + 29 * (k % n)) % 256) for k in range(conversions)])
        check('final_run_state', (adc.scan is not None) == repeat)
        totals['histories'] += 1
        totals['conversions'] += conversions
        totals['cycles'] += horizon
    return dict(**totals, assertions=sum(counts.values()), counts=counts)


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True))

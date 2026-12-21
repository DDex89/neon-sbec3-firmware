"""Synthetic ADC input-source bridge test; no firmware execution or hardware I/O."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
from crank_cam_fixture import Bench, ADC_DIRECT


def run():
    counts = {}
    def check(name, condition):
        if not condition:
            raise AssertionError(name)
        counts[name] = counts.get(name, 0) + 1

    histories = conversions = ticks = 0
    for offset in range(8):
        for length in (4, 8):
            for sts in (2, 4, 8, 16):
                for seed in (0, 41, 255):
                    bench = Bench(bytes(262144), {}, {'cam': 0, 'crank': 0}, [], None, 0, {}, 16780000)
                    results = [None] * length
                    expected = [None] * length
                    channels = [(offset + i) % 8 for i in range(length)]
                    for i, ch in enumerate(channels):
                        want = (seed + 37 * i + 19 * ch) % 256
                        before = (want + 1) % 256
                        after = (want + 2) % 256
                        bench.adc_in.update({name: before for name in ADC_DIRECT})
                        ticks += 4 + sts - 1
                        check('before_sample', results == expected)
                        bench.adc_in[ADC_DIRECT[ch]] = want
                        held = bench.adc_value(ch)
                        ticks += 1
                        check('sample_from_bench', held == want)
                        bench.adc_in[ADC_DIRECT[ch]] = after
                        check('source_changes', bench.adc_value(ch) == after)
                        check('held_independent', held == want and results == expected)
                        ticks += 10
                        results[i] = held
                        expected[i] = want
                        check('publication', results == expected)
                        check('aligned_views', held * 256 == want << 8 and held == want)
                        conversions += 1
                    check('sequence_complete', results == expected)
                    histories += 1
    return dict(histories=histories, conversions=conversions, abstract_adc_ticks=ticks,
                assertions=sum(counts.values()), counts=counts)


if __name__ == '__main__':
    print(json.dumps(run(), indent=2, sort_keys=True))

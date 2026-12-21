"""Offline synthetic sensor composition; no ECU, hardware or ROM interfaces."""
from itertools import product
import json
from b04_adc_model import ADC, Scan
from b04_analog_observation import Observation, SourceStore, UNITS
from b04_temperature_source import TemperatureSource


NAMES = ('MAP', 'TPS', 'ECT', 'IAT', 'VBAT', 'VREF', 'O2_UP', 'O2_DOWN')
# Artificial curves only. Neither curve represents a stock calibration.
CURVES = {'a': ((-40, 0), (80, 240)), 'b': ((-40, 20), (80, 140))}


def encode(curve, t):
    (x0, y0), (x1, y1) = curve
    return y0 + (t - x0) * (y1 - y0) // (x1 - x0)


def run():
    counts = {}
    def ck(name, ok):
        if not ok:
            raise AssertionError(name)
        counts[name] = counts.get(name, 0) + 1

    histories = conversions = thermal = 0
    for profile, reverse, seed, flip in product(('A', 'B'), (False, True), (0, 19, 97), (0, 1)):
        store = SourceStore()
        captured = SourceStore()
        names = NAMES[::-1] if reverse else NAMES
        adc = ADC(7)
        period = 18 * adc.divisor
        aperture = 8 * adc.divisor
        sample_log = []
        adc.start(Scan(tuple(range(8)), 8, 4, True))
        store.publish(Observation('BARO', 'engineering', 'kPa_abs', 100, 0, 'synthetic', profile))

        def get(q, layer, tick):
            item = store.read(q, layer, tick, period, 'synthetic', profile)
            if item is None:
                raise ValueError('missing synthetic input')
            return int(item.value)

        def range_at(ch, tick):
            return ('a', 'b')[(ch + flip + tick // (8 * period)) % 2]

        provider = TemperatureSource(CURVES, encode,
            [i for i, q in enumerate(names) if q in ('ECT', 'IAT')],
            lambda ch, tick: get(names[ch], 'engineering', tick), range_at,
            lambda ch, tick: get(names[ch], 'code', tick))

        def sample(ch, tick):
            value = provider(ch, tick)
            sample_log.append((names[ch], tick, value))
            return value

        ck('missing_not_zero', store.read('MAP', 'code', 0, period, 'synthetic', profile) is None)
        for k in range(16):
            ch = k % 8
            q = names[ch]
            at = k * period + aperture
            end = (k + 1) * period
            temp = q in ('ECT', 'IAT')
            layer, unit = ('engineering', 'degC') if temp else ('code', 'count')
            value = (seed + k * 7) % 100 - 30 if temp else (seed + k * 11) % 255
            original = Observation(q, layer, unit, value, at - 1, 'synthetic', profile)
            store.publish(original)
            # Other representation is independently supplied, never inferred.
            store.publish(Observation(q, 'voltage', 'mV', 500 + k, at - 1, 'synthetic', profile))
            ck('input_profile_isolation', store.read(q, layer, at, period, 'synthetic', 'other') is None)
            adc.advance(at - adc.clock, sample)
            if temp:
                r = ('a', 'b')[(ch + flip + k // 8) % 2]
                want = 2 * (value + 40) if r == 'a' else value + 60
                thermal += 1
            else:
                want = value
            ck('sample_provenance', sample_log[-1] == (q, at, want))
            store.publish(Observation(q, layer, unit, value + 1, at + 1, 'synthetic', profile))
            adc.advance(end - adc.clock, sample)
            actual = adc.read(ch)
            ck('held_sample', actual == want)
            captured.publish(Observation(q, 'code', 'count', actual, at, 'synthetic', profile))
            out = captured.read(q, 'code', end, period, 'synthetic', profile)
            ck('capture_timestamp', out is not None and out.tick == at and out.value == want)
            ck('source_is_newer', store.read(q, layer, end, period, 'synthetic', profile).value == value + 1)
            ck('voltage_unchanged', store.read(q, 'voltage', end, period, 'synthetic', profile).value == 500 + k)
            ck('capture_not_voltage', captured.read(q, 'voltage', end, period, 'synthetic', profile) is None)
            ck('ambient_independence', store.read('BARO', 'engineering', end, end, 'synthetic', profile).value == 100)
            ck('ambient_not_adc', captured.read('BARO', 'code', end, end, 'synthetic', profile) is None)
            ck('capture_stale', captured.read(q, 'code', end + period, period, 'synthetic', profile) is None)
            conversions += 1
        ck('complete', adc.done and len(sample_log) == 16)
        histories += 1
    return dict(histories=histories, conversions=conversions, temperature=thermal,
                assertions=sum(counts.values()), counts=counts)


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True))

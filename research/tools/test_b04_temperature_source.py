"""Test temperature-source composition with existing encoder and ADC model.

Usage: python test_b04_temperature_source.py path/to/crank_cam_fixture.py
Only the named, pure thermal helper is extracted from the supplied source.
"""
import ast
import itertools
import json
import sys
from fractions import Fraction
from pathlib import Path
from b04_adc_model import ADC, Scan
from b04_temperature_source import TemperatureSource

CURVES = {
    'cold': ((0, 211), (83, 171), (215, 120), (230, 110), (241, 100), (246, 94), (255, 73)),
    'hot': ((66, 255), (87, 241), (197, 181), (255, 141)),
}


def load_encoder(path):
    parsed = ast.parse(Path(path).read_text(encoding='utf-8'))
    node, = [n for n in parsed.body if isinstance(n, ast.FunctionDef) and n.name == 'thermistor_raw']
    scope = {}
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(path), 'exec'), scope)
    return scope['thermistor_raw']


def oracle(curve, temp):
    y = temp + 128
    if y >= curve[0][1]:
        return curve[0][0]
    if y <= curve[-1][1]:
        return curve[-1][0]
    for (a, b), (c, d) in zip(curve, curve[1:]):
        if d <= y <= b:
            return round(Fraction(a) + Fraction((b-y)*(c-a), b-d))
    raise AssertionError('uncovered temperature')


def run(encode):
    counts = {}
    def ck(name, ok):
        if not ok:
            raise AssertionError(name)
        counts[name] = counts.get(name, 0) + 1

    histories = samples = 0
    # Abstract channels, not stock hardware pin assignments.
    for prs, sts, mode, ect, iat in itertools.product(
            (3, 7, 15), (2, 16), (0, 1), (-40, 0, 20, 60, 100), (-20, 15, 45, 85)):
        d = 2*(prs+1)
        period = (4+sts+10)*d
        adc = ADC(prs)
        adc.start(Scan((0, 1, 2, 3), 8, sts, True))
        def temp(ch, tick):
            return (ect if ch == 0 else iat) + tick//(4*period)*5
        def selected(ch, tick):
            return ('cold', 'hot')[(mode + ch + tick//(4*period)) % 2]
        def fallback(ch, tick):
            return (ch*31+tick) % 256
        provider = TemperatureSource(CURVES, encode, (0, 1), temp, selected, fallback)
        expected = [None]*8
        for k in range(8):
            ch = k%4
            sample_at = k*period+(4+sts)*d
            end = (k+1)*period
            adc.advance(end-adc.clock-1, provider)
            ck('no_early_publication', adc.results == expected)
            adc.advance(1, provider)
            want = oracle(CURVES[selected(ch,sample_at)], temp(ch,sample_at)) if ch in (0,1) else fallback(ch,sample_at)
            expected[ch] = (want,8)
            ck('independent_oracle', adc.results == expected)
            ck('readback', adc.read(ch) == want)
            samples += 1
        ck('continuous_scan', adc.done and adc.scan is not None)
        histories += 1
    return dict(histories=histories, samples=samples, assertions=sum(counts.values()), counts=counts)


if __name__ == '__main__':
    print(json.dumps(run(load_encoder(sys.argv[1])), sort_keys=True))

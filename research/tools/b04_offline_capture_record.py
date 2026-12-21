"""Offline capture metadata and regression; no ECU or device interfaces."""
from dataclasses import dataclass
from itertools import product
import json
from b04_analog_observation import Observation, UNITS


@dataclass(frozen=True)
class CaptureRecord:
    sample: Observation
    bits: int
    published: int

    def __post_init__(self):
        if self.sample.layer != 'code' or self.sample.unit != 'count':
            raise ValueError('expected ADC code observation')
        if type(self.bits) is not int or self.bits not in (8, 10):
            raise ValueError('unsupported resolution')
        if not 0 <= self.sample.value < 2 ** self.bits:
            raise ValueError('code outside resolution')
        if type(self.published) is not int or self.published < self.sample.tick:
            raise ValueError('publication before acquisition')

    def visible_at(self, tick, max_age, basis, profile):
        if type(tick) is not int or type(max_age) is not int or tick < 0 or max_age < 0:
            raise ValueError('invalid time query')
        if tick < self.published or tick - self.sample.tick > max_age:
            return None
        if (basis, profile) != (self.sample.basis, self.sample.profile):
            return None
        return self.sample


def run():
    counts = {}
    def ck(name, good):
        if not good:
            raise AssertionError(name)
        counts[name] = counts.get(name, 0) + 1

    def rejects(fn):
        try:
            fn()
        except ValueError:
            return True
        return False

    histories = 0
    for q, bits, basis, profile, delay, fraction in product(
            UNITS, (8, 10), ('synthetic', 'nominal', 'measured'),
            ('A', 'B'), (0, 1, 20), (0, 1, 2)):
        value = (0, (2 ** bits - 1) // 2, 2 ** bits - 1)[fraction]
        sample = Observation(q, 'code', 'count', value, 30, basis, profile)
        pub = 30 + delay
        record = CaptureRecord(sample, bits, pub)
        ck('identity', record.sample == sample and record.bits == bits and record.published == pub)
        ck('not_yet_visible', record.visible_at(pub - 1, delay + 1, basis, profile) is None)
        ck('visible_on_publication', record.visible_at(pub, delay, basis, profile) == sample)
        ck('inclusive_age', record.visible_at(pub + 3, delay + 3, basis, profile) == sample)
        ck('stale_by_acquisition', record.visible_at(pub + 3, delay + 2, basis, profile) is None)
        ck('wrong_basis', record.visible_at(pub, delay, 'other', profile) is None)
        ck('wrong_profile', record.visible_at(pub, delay, basis, 'other') is None)
        ck('oversize_code', rejects(lambda: CaptureRecord(
            Observation(q, 'code', 'count', 2 ** bits, 30, basis, profile), bits, pub)))
        ck('wrong_layer', rejects(lambda: CaptureRecord(
            Observation(q, 'voltage', 'mV', value, 30, basis, profile), bits, pub)))
        ck('reverse_time', rejects(lambda: CaptureRecord(sample, bits, 29)))
        histories += 1
    return dict(histories=histories, assertions=sum(counts.values()), counts=counts)


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True))

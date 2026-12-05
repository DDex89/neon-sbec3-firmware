#!/usr/bin/env python3
"""Synthetic observation provenance contract. No ECU, ROM, IRQ or hardware model.
Time is a dimensionless fixture tick; all schedules are invented for the test.
"""
from dataclasses import dataclass
from itertools import product
import hashlib

@dataclass(frozen=True)
class Observation:
    tick: int
    value: int

def sample(channel, tick, profile):
    if profile == 0:
        return (110, 190)[channel]
    if profile == 1:
        return (85 + tick // 3, 195 - tick // 9)[channel]
    return (90 + (tick // 7) % 9, 180 + (tick // 11) % 7)[channel]

def main():
    n, publications, observations, mismatches = 0, 0, 0, 0
    digest = hashlib.sha256()
    # Three abstract cadences; not measurements of any production system.
    for periods in product((1, 2, 4), repeat=3):
        for profile in range(3):
            n += 1
            mp, bp, dp = periods
            map_obs = ref_obs = derived = None
            for tick in range(96):
                if tick % mp == 0:
                    map_obs = Observation(tick, sample(0, tick, profile))
                if tick % bp == 0:
                    ref_obs = Observation(tick, sample(1, tick, profile))
                if tick % dp == 0:
                    derived = (tick, map_obs, ref_obs, max(ref_obs.value - map_obs.value, 0))
                    publications += 1
                # Independent closed-form calendar, not the update implementation.
                expected_map_tick = tick - tick % mp
                expected_ref_tick = tick - tick % bp
                output_tick = tick - tick % dp
                source_m = output_tick - output_tick % mp
                source_b = output_tick - output_tick % bp
                a, b = sample(0, source_m, profile), sample(1, source_b, profile)
                expect = (output_tick, Observation(source_m, a), Observation(source_b, b), b-a if b>=a else 0)
                actual = (map_obs.tick, ref_obs.tick, derived)
                expected = (expected_map_tick, expected_ref_tick, expect)
                if actual != expected:
                    mismatches += 1
                assert actual == expected
                assert 0 <= derived[3] <= 255
                assert source_m <= output_tick <= tick and source_b <= output_tick
                observations += 1
                digest.update(f'{periods},{profile},{tick},{actual}\n'.encode())
    print(f'profiles={n} observations={observations} publications={publications} discrepancies={mismatches}')
    print('trace_sha256='+digest.hexdigest())

if __name__ == '__main__':
    main()

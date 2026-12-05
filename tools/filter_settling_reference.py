#!/usr/bin/env python3
"""Constant-input fixed-point filter settling; mathematical model only."""
import hashlib
from array import array

LIMIT = 255 * 256


def step(word, target, coefficient):
    return target * 256 if coefficient == 0 else word + (target - word // 256) * coefficient


def direct(word, target, coefficient):
    count = 0
    while word // 256 != target:
        previous = word
        word = step(word, target, coefficient)
        assert 0 <= word <= 65535
        assert min(previous // 256, target) <= word // 256 <= max(previous // 256, target)
        assert word != previous
        count += 1
        assert count <= LIMIT
    assert step(word, target, coefficient) // 256 == target
    return count


def main():
    states = comparisons = zero_checks = 0
    digest = hashlib.sha256()
    print('coefficient,max_updates,first_worst_distance')
    for c in range(1, 256):
        counts = array('H', [0]) * (LIMIT + 1)
        for distance in range(1, LIMIT + 1):
            remainder = distance - ((distance + 255) // 256) * c
            counts[distance] = 1 + (counts[remainder] if remainder > 0 else 0)
            states += 1
        maximum = max(counts)
        worst = counts.index(maximum)
        assert maximum <= LIMIT
        for d in sorted({1, 2, 127, 128, 255, 256, 257, 511, 512, 513, 32768, LIMIT-1, LIMIT, worst}):
            # Full-range rising and falling; independent original word recurrence.
            assert direct(LIMIT - d, 255, c) == counts[d]
            assert direct(255 + d, 0, c) == counts[d]
            comparisons += 2
            # Translate both initial states by a whole number of byte units where possible.
            if d <= 128 * 256:
                assert direct(128 * 256 - d, 128, c) == counts[d]
                comparisons += 1
                if d <= 127 * 256:
                    assert direct(128 * 256 + 255 + d, 128, c) == counts[d]
                    comparisons += 1
        line = f'{c},{maximum},{worst}'
        print(line)
        digest.update((line + '\n').encode())
    for target in range(256):
        for word in (0, 1, 255, 256, 32767, 32768, 65534, 65535):
            assert step(word, target, 0) == 256 * target
            zero_checks += 1
    print(f'distance_coefficient_states={states} direct_trajectory_checks={comparisons} zero_coefficient_checks={zero_checks}')
    print('summary_sha256=' + digest.hexdigest())


if __name__ == '__main__':
    main()

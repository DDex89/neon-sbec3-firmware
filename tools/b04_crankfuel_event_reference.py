"""Pure four-cylinder event-number arithmetic, independent of CPU execution.

Inputs are numeric observations from the original ROM/trace. This module does
not choose any controller path, alter start authorization, or write ECU state.
Use the returned number only to check an event-number store that was observed.
"""
from itertools import product


def event_number(words, hold, offset):
    if len(words) != 6 or any(not 0 <= w <= 65535 for w in words):
        raise ValueError('six original unsigned words required')
    if not 0 <= hold <= 255 or not 0 <= offset <= 255:
        raise ValueError('byte inputs required')
    high, low = hold & 0xf0, hold & 7
    first = words[1] if high == 0 else words[2] if high == 16 else 0
    second = 0 if low == 0 else words[3] if low == 1 else words[4] if low == 2 else words[5]
    adjusted = (words[0] - first - second) & 65535
    reference = 69 + 180 * (int(offset > 6) + int(offset > 36))
    delta = (reference - adjusted) & 65535
    nonnegative = delta if delta < 32768 else 0
    quotient, remainder = divmod(nonnegative, 180)
    stored = (quotient + int(hold in (8, 24, 40))) & 255
    return adjusted, delta, quotient, remainder, stored


def independent(words, hold, offset):
    # Integer formulation using modular reduction and explicit signed conversion.
    high, low = hold // 16, hold % 8
    a = words[0] - ({0: words[1], 1: words[2]}.get(high, 0))
    if low:
        a -= words[min(low, 3) + 2]
    a %= 65536
    base = 69 if offset <= 6 else 249 if offset <= 36 else 429
    signed = (base - a + 32768) % 65536 - 32768
    distance = max(signed, 0)
    q = distance // 180
    return a, (base-a) % 65536, q, distance-q*180, (q + (1 if hold in (8,24,40) else 0)) % 256


def selftest():
    # Synthetic arithmetic cases only; these are not ROM calibrations.
    vectors = ((0,0,0,0,0,0), (69,1,2,3,4,5),
               (32768,65535,1,32767,32768,65535),
               (65535,1,32768,65535,0,32767))
    count = 0
    for words, hold, offset in product(vectors, range(256), range(256)):
        a = event_number(words,hold,offset)
        b = independent(words,hold,offset)
        if a != b:
            raise AssertionError((words,hold,offset,a,b))
        count += 1
    print('REFERENCE_SELFTEST PASS', count, 'synthetic arithmetic cases; NO CPU EXECUTION')


if __name__ == '__main__':
    selftest()

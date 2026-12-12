"""Pure data-flow reference for stock CrankFuel operand preparation; no CPU or I/O.

The producer reference describes a calculation only after the original controller
has selected that path. It does not select the path, model start authorization,
or provide a substitute for original entry/return or startup-state provenance.
"""
from b04_crankfuel_lookup2d_native import TABLES as T2, points, oracle as lookup2
from b04_lookup3d_native import TABLES as T3, oracle as lookup3
from b04_crankfuel_tail_native import model as tail


def byte_inputs(*values):
    if any(not isinstance(v, int) or not 0 <= v <= 255 for v in values):
        raise ValueError('expected raw byte inputs')


def l2(n, name, x):
    _, _, raw = next(t for t in T2[n] if t[0] == name)
    return lookup2(points(raw), x)


def l3(n, table, row, col):
    _, (axis, values) = T3[n][table]
    return lookup3(axis, (values,) * len(axis), row, col)


def prelude(n, coolant, events, ethanol):
    byte_inputs(coolant, events, ethanol)
    limit = 128 if n == 'G' else 160
    adjusted = coolant
    if coolant <= limit and events:
        adjusted = min(limit, coolant + l2(n, 'CrankCoolantAdder', events))
    scaled = l2(n, 'CrankEthanolScale', ethanol)
    return adjusted, l3(n, 1, scaled, coolant)


def producer(n, coolant, crank_coolant, retained_coolant, monitor, data,
             segment, throttle_open, ethanol_scaled, rpm, decay, baro, vacuum,
             battery_temp):
    byte_inputs(coolant, crank_coolant, retained_coolant, ethanol_scaled,
                rpm, decay, baro, vacuum, battery_temp)
    if any(type(v) is not bool for v in (monitor, data, segment, throttle_open)):
        raise ValueError('expected Boolean condition observations')
    extra = n == 'F' and segment
    scratch_c = retained_coolant if monitor and data and extra else (
        min(coolant, retained_coolant) if monitor and data else coolant)
    column = scratch_c if monitor and (data or extra) else (
        crank_coolant if throttle_open else max(crank_coolant, 99))
    base = l3(n, 0, ethanol_scaled, column)
    rpm_name = 'CrankRpmDecayClosed' if throttle_open else 'CrankRpmDecay'
    d2 = l2(n, rpm_name, rpm) * l2(n, 'CrankRpmDecayWeight', scratch_c)
    d4 = l2(n, 'CrankV0769Decay', decay) * l2(n, 'CrankV0769DecayWeight', scratch_c)
    last = l2(n, 'CrankBaroDecay', baro)
    d6 = last * l2(n, 'CrankBaroDecayWeight', scratch_c)
    v = l2(n, 'CrankVacuumFactor', vacuum)
    add = l2(n, 'CrankCoolantAdder2', scratch_c) if battery_temp <= 88 else 0
    return dict(column=column, scratch_c=scratch_c, scratch_e=last,
                scratch0=base * base, scratch2=(-d2) & 65535,
                scratch4=(-d4) & 65535, scratch6=(-d6) & 65535,
                scratch8=v * 256, scratch_a=add * 256,
                lookup_result=add if battery_temp <= 88 else v,
                extra_lookup=battery_temp <= 88)


def composed_tail(n, p):
    values = tuple(p[k] for k in ('scratch0', 'scratch2', 'scratch4',
                                  'scratch6', 'scratch8', 'scratch_a'))
    return tail(n, values, p['scratch_c'])

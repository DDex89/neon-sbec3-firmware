"""Standalone synthetic observation-contract regression."""
import itertools
import json
from b04_analog_observation import Observation, SourceStore, UNITS


def run():
    counts = {}
    def ck(name, condition):
        if not condition:
            raise AssertionError(name)
        counts[name] = counts.get(name, 0) + 1

    def rejects(fn):
        try:
            fn()
        except ValueError:
            return True
        return False

    histories = 0
    for q, layer, basis, profile, value, age in itertools.product(
            UNITS, ("engineering", "voltage", "code"),
            ("synthetic", "nominal", "measured"), ("A", "B"),
            (0, 17, 100), (0, 1, 10)):
        unit = UNITS[q] if layer == "engineering" else ("mV" if layer == "voltage" else "count")
        item = Observation(q, layer, unit, value, 20, basis, profile)
        store = SourceStore()
        ck("missing", store.read(q, layer, 20, age, basis, profile) is None)
        store.publish(item)
        ck("inclusive_age", store.read(q, layer, 20+age, age, basis, profile) == item)
        ck("stale", store.read(q, layer, 21+age, age, basis, profile) is None)
        ck("future", store.read(q, layer, 19, age, basis, profile) is None)
        ck("profile", store.read(q, layer, 20, age, basis, "other") is None)
        ck("basis", store.read(q, layer, 20, age, "other", profile) is None)
        ck("other_quantity", all(store.read(other, layer, 20, age, basis, profile) is None
                                 for other in UNITS if other != q))
        ck("other_layer", all(store.read(q, other, 20, age, basis, profile) is None
                              for other in ("engineering", "voltage", "code") if other != layer))
        ck("wrong_unit", rejects(lambda: Observation(q, layer, "invalid", value, 20, basis, profile)))
        ck("duplicate_time", rejects(lambda: store.publish(item)))
        newer = Observation(q, layer, unit, value+1, 21, basis, profile)
        store.publish(newer)
        ck("latest", store.read(q, layer, 21, age, basis, profile) == newer)
        ck("old_write", rejects(lambda: store.publish(item)))
        histories += 1
    return dict(histories=histories, assertions=sum(counts.values()), counts=counts)


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True))

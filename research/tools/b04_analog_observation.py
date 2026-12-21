"""Typed synthetic sensor observations; no hardware or firmware interface."""
from dataclasses import dataclass
from math import isfinite

UNITS = {
    "MAP": "kPa_abs", "BARO": "kPa_abs", "TPS": "percent",
    "ECT": "degC", "IAT": "degC", "VBAT": "mV", "VREF": "mV",
    "O2_UP": "mV", "O2_DOWN": "mV",
}


@dataclass(frozen=True)
class Observation:
    quantity: str
    layer: str
    unit: str
    value: float
    tick: int
    basis: str
    profile: str

    def __post_init__(self):
        if self.quantity not in UNITS or self.layer not in ("engineering", "voltage", "code"):
            raise ValueError("quantity or layer")
        expected = UNITS[self.quantity] if self.layer == "engineering" else (
            "mV" if self.layer == "voltage" else "count")
        if self.unit != expected or not isfinite(self.value):
            raise ValueError("unit or value")
        if self.layer == "code" and (self.value < 0 or int(self.value) != self.value):
            raise ValueError("code")
        if type(self.tick) is not int or self.tick < 0:
            raise ValueError("timestamp")
        if self.basis not in ("synthetic", "nominal", "measured") or not self.profile.strip():
            raise ValueError("provenance")


class SourceStore:
    """Last published observation per quantity/layer; no implicit conversion."""

    def __init__(self):
        self._items = {}

    def publish(self, item):
        key = (item.quantity, item.layer)
        old = self._items.get(key)
        if old is not None and item.tick <= old.tick:
            raise ValueError("non-increasing timestamp")
        self._items[key] = item

    def read(self, quantity, layer, tick, max_age, basis, profile):
        if type(tick) is not int or type(max_age) is not int or tick < 0 or max_age < 0:
            raise ValueError("query time")
        item = self._items.get((quantity, layer))
        if item is None or not 0 <= tick - item.tick <= max_age:
            return None
        if (item.basis, item.profile) != (basis, profile):
            return None
        return item

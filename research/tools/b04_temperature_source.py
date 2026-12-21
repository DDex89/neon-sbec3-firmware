"""Table-backed synthetic temperature inputs, independent of ECU registers."""


class TemperatureSource:
    """Compose an existing curve encoder with per-channel temperature/range sources.

    Range labels are supplied explicitly by the caller, not inferred from codes.
    The interface is an 8-bit synthetic ADC source; physical settling is excluded.
    """

    def __init__(self, tables, encode, channels, temperature, selected_range, fallback):
        self.tables = {key: tuple(tuple(p) for p in curve) for key, curve in tables.items()}
        self.encode = encode
        self.channels = frozenset(channels)
        self.temperature = temperature
        self.selected_range = selected_range
        self.fallback = fallback

    def __call__(self, channel, tick):
        if channel not in self.channels:
            return self.fallback(channel, tick)
        curve = self.tables[self.selected_range(channel, tick)]
        return self.encode(curve, self.temperature(channel, tick))

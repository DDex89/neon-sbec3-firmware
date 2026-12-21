"""Collect completed fixed-reference regression cases; no clock measurements."""
from collections import Counter


class CompletionCollector:
    def __init__(self, forms):
        self._clt = {
            key: row["fixed_clt"] for key, row in forms.items()
            if row["kind"] == "fixed"
        }
        if any(type(v) is not int or v <= 0 for v in self._clt.values()):
            raise ValueError("invalid fixed reference")
        self._counts = Counter()
        self._sealed = False

    def record(self, form_id, nominal_clt):
        if self._sealed:
            raise RuntimeError("collector sealed")
        if (form_id not in self._clt or type(nominal_clt) is not int
                or nominal_clt != self._clt[form_id]):
            raise ValueError("nonfixed, unknown or inconsistent form")
        self._counts[form_id] += 1

    def finish(self, completed, nominal_clt):
        if self._sealed:
            raise RuntimeError("collector sealed")
        rows = [{"formId": key, "completed": n, "nominalClt": n * self._clt[key]}
                for key, n in sorted(self._counts.items())]
        if (type(completed) is not int or type(nominal_clt) is not int
                or completed != sum(row["completed"] for row in rows)
                or nominal_clt != sum(row["nominalClt"] for row in rows)):
            raise ValueError("completion or nominal total mismatch")
        self._sealed = True
        return rows

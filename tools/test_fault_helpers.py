import unittest
from fault_helpers import (fault_table_bounds, fault_row_code, fault_bits, code_bitmap_bases,
                           code_fault_table, resolve_fault_layout)


def image(start, rows):
    return bytes(start) + b''.join(bytes(row) for row in rows)


def annotation(start):
    return {"special": {"%04X" % start: {"kind": "fault", "row_size": 10, "rows": 256}}}


def row(index, mask=1, offset=0, code=0):
    return [index, 1, 0, 0xC3, mask, offset, code >> 8, code & 255, 0, 0]


class FaultTableTests(unittest.TestCase):
    def test_image_specific_codes(self):
        for start, code in [(0x3505, 0x0751), (0x3530, 0x0133)]:
            d = image(start, [row(0, code=code), row(1, 2, code=0)])
            t = fault_table_bounds(d, annotation(start))
            self.assertEqual(t, (start, 2))
            self.assertEqual(fault_bits(d, t)["FaultSet00"]["0"], "P%04X" % code)
            self.assertEqual(fault_bits(d, t)["FaultMem00"]["0"], "P%04X" % code)
            self.assertEqual(fault_row_code(d, start + 10, t), "fault row $01, no P-code")
            self.assertIsNone(fault_row_code(d, start + 1, t))
            self.assertIsNone(fault_row_code(d, start + 20, t))

    def test_unknown_table(self):
        d = image(16, [row(0, code=0x0340)])
        t = fault_table_bounds(d, {})
        self.assertEqual(t, (0, 0))
        self.assertEqual(dict(fault_bits(d, t)), {})

    def test_numbering_and_truncation(self):
        d = image(16, [row(0), row(2), row(3)])
        self.assertEqual(fault_table_bounds(d, annotation(16)), (16, 1))
        d = image(16, [row(0), row(1)])[:-1]
        self.assertEqual(fault_table_bounds(d, annotation(16)), (16, 1))

    def test_ambiguous_and_invalid_bits(self):
        d = image(16, [row(0, code=0x0340), row(1, code=0x0601), row(2, 3),
                       row(3, 1, 0x1C), row(4, 4, 3, 0x0203)])
        t = fault_table_bounds(d, annotation(16))
        bits = fault_bits(d, t)
        self.assertEqual(dict(bits), {"FaultSet03": {"2": "P0203"}, "FaultMem03": {"2": "P0203"}})

    def test_names_from_ram(self):
        # a bitmap byte carrying another name gets the rows of its real offset
        d = image(16, [row(0, 1, 5, 0x0107), row(1, 1, 0x12, 0x0703)])
        t = fault_table_bounds(d, annotation(16))
        ram = {0x133: "FaultSet00", 0x138: "OtherName", 0x77: "FaultMem00"}
        bits = fault_bits(d, t, ram)
        self.assertEqual(bits["OtherName"], {"0": "P0107"})
        self.assertEqual(bits["FaultSet12"], {"0": "P0703"})
        self.assertEqual(bits["FaultMem05"], {"0": "P0107"})
        self.assertNotIn("FaultSet05", bits)


def report_fault(set_base, mem_base):
    # LDE #mem ... ADDE #set ; SUBE #mem
    m = mem_base.to_bytes(2, "big")
    return b"\x37\x35" + m + bytes(18) + b"\x37\x31" + set_base.to_bytes(2, "big") + b"\x37\x30" + m


class CodeLayoutTests(unittest.TestCase):
    def table(self, start, n):
        return image(start, [row(i, 1 << (i % 8), i // 8, 0x0100 + (3 * i) % 256) for i in range(n)])

    def test_bases_from_code(self):
        d = bytes(100) + report_fault(0x0163, 0x0078) + bytes(20)
        self.assertEqual(code_bitmap_bases(d), (0x0163, 0x0078))
        self.assertIsNone(code_bitmap_bases(d + d))           # two forms: ambiguous
        self.assertIsNone(code_bitmap_bases(bytes(30) + d[122:]))  # no LDE #mem before it

    def test_table_from_code(self):
        d = self.table(0x40, 80)
        self.assertEqual(code_fault_table(d), (0x40, 80))
        self.assertEqual(code_fault_table(self.table(0x40, 20)), (0, 0))  # too short
        self.assertEqual(code_fault_table(d + d), (0, 0))                 # two runs

    def test_code_wins_and_warns(self):
        d = self.table(0x40, 80) + report_fault(0x0163, 0x0078)
        ram = {0x0133: "FaultSet00", 0x0077: "FaultMem00", 0x0163: "Moved"}
        table, bases, warnings = resolve_fault_layout(d, annotation(0x40), ram)
        self.assertEqual((table, bases), ((0x40, 80), {"FaultSet": 0x0163, "FaultMem": 0x0078}))
        self.assertEqual(len(warnings), 2)
        self.assertEqual(fault_bits(d, table, ram, bases)["Moved"]["0"], "P0100")
        table, bases, warnings = resolve_fault_layout(d, annotation(0x40),
                                                      {0x0163: "FaultSet00", 0x0078: "FaultMem00"})
        self.assertEqual(warnings, [])

    def test_fallback_to_annotations(self):
        d = image(16, [row(0, code=0x0703)])
        table, bases, warnings = resolve_fault_layout(d, annotation(16), {0x0133: "FaultSet00"})
        self.assertEqual((table, bases), ((16, 1), {"FaultSet": 0x0133}))
        self.assertEqual(len(warnings), 2)


if __name__ == "__main__":
    unittest.main()

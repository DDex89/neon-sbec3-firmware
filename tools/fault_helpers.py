"""Image-local SBEC3 fault table decoding.

The fault table and the two bitmap bases are read from the image itself when its code has the
SBEC3 ReportFault form; the annotations are then only a cross-check (see resolve_fault_layout).
Without that form the annotations are used as before."""
import collections
import re
FAULT_ROW_SIZE = 10
FAULT_BITMAP_BYTES = 0x1C


def fault_table_bounds(data, annotations):
    """Return the start and numbered row count of this image's annotated fault table."""
    tables = [(int(k, 16), v) for k, v in annotations.get("special", {}).items()
              if v.get("kind") == "fault" and v.get("row_size") == FAULT_ROW_SIZE]
    if len(tables) != 1:
        return 0, 0
    start, _ = tables[0]
    if not 0 <= start < len(data):
        return 0, 0
    n = 0
    while (n < 256 and start + FAULT_ROW_SIZE * (n + 1) <= len(data)
           and data[start + FAULT_ROW_SIZE * n] == n):
        n += 1
    return start, n


# ReportFault turns a FaultMem pointer into the FaultSet pointer: ADDE #FaultSet00; SUBE #FaultMem00
REPORT_FAULT_BASES = re.compile(re.escape(b"\x37\x31") + b"(..)" + re.escape(b"\x37\x30") + b"(..)", re.S)


def code_bitmap_bases(data):
    """FaultSet00 and FaultMem00 Z offsets from the one ADDE #set / SUBE #mem pair, or None.

    The pair must occur exactly once and an LDE #mem must precede it within 40 bytes (the start
    of the ReportFault pointer computation); anything else returns None."""
    hits = []
    for m in REPORT_FAULT_BASES.finditer(data):
        mem = m.group(2)
        if data.rfind(b"\x37\x35" + mem, max(0, m.start() - 40), m.start()) >= 0:
            hits.append((int.from_bytes(m.group(1), "big"), int.from_bytes(mem, "big")))
    if len(hits) != 1:
        return None
    return hits[0]


def code_fault_table(data, min_rows=64):
    """Start and row count of the one fault table found by its row structure, or (0, 0).

    The start is the one place where at least min_rows rows qualify: byte 0 is the row index,
    byte 4 (mask) has at most one bit set and byte 5 (bitmap offset) is below FAULT_BITMAP_BYTES.
    No such place, or two, returns (0, 0). The row count is then taken as in fault_table_bounds."""
    found = []
    for start in range(0, len(data) - FAULT_ROW_SIZE * 3):
        if data[start] or data[start + 10] != 1 or data[start + 20] != 2:
            continue
        n = 0
        while (n < 256 and start + FAULT_ROW_SIZE * (n + 1) <= len(data)
               and data[start + FAULT_ROW_SIZE * n] == n):
            row = data[start + FAULT_ROW_SIZE * n:start + FAULT_ROW_SIZE * (n + 1)]
            if row[5] >= FAULT_BITMAP_BYTES or bin(row[4]).count("1") > 1:
                break
            n += 1
        if n >= min_rows:
            found.append(start)
    if len(found) != 1:
        return 0, 0
    # count the rows the same way as fault_table_bounds (numbered rows only)
    return fault_table_bounds(data, {"special": {"%X" % found[0]: {"kind": "fault", "row_size": FAULT_ROW_SIZE}}})


def resolve_fault_layout(data, annotations, ram):
    """Return (table, bases, warnings) for one image.

    table is (start, rows); bases maps "FaultSet"/"FaultMem" to a Z offset. Values found in the
    code win; the annotated table and the RAM names FaultSet00/FaultMem00 are used when the code
    gives nothing, and every disagreement between the two is reported in warnings."""
    warnings = []
    ann_table = fault_table_bounds(data, annotations)
    code_table = code_fault_table(data)
    table = code_table if code_table[1] else ann_table
    if code_table[1] and ann_table[1] and code_table[0] != ann_table[0]:
        warnings.append("fault table: code $%05X, annotation $%05X; using the code" % (code_table[0], ann_table[0]))
    if not code_table[1] and ann_table[1]:
        warnings.append("fault table: not found in the code; using the annotation $%05X" % ann_table[0])
    ann_bases = {}
    for off, n in (ram or {}).items():
        if n in ("FaultSet00", "FaultMem00"):
            ann_bases[n[:8]] = off
    code = code_bitmap_bases(data)
    bases = dict(ann_bases)
    if code:
        for arr, off in zip(("FaultSet", "FaultMem"), code):
            if arr in ann_bases and ann_bases[arr] != off:
                warnings.append("%s00: code $%04X, RAM annotation $%04X; using the code" % (arr, off, ann_bases[arr]))
            bases[arr] = off
    elif ann_bases:
        warnings.append("bitmap bases: ReportFault form not found in the code; using the RAM annotation")
    return table, bases, warnings


def fault_row_code(data, address, table):
    """Decode a row pointer only if it points to a complete, numbered row."""
    start, count = table
    delta = address - start
    if not 0 <= delta < count * FAULT_ROW_SIZE or delta % FAULT_ROW_SIZE:
        return None
    row = data[address:address + FAULT_ROW_SIZE]
    if len(row) != FAULT_ROW_SIZE or row[0] != delta // FAULT_ROW_SIZE:
        return None
    if row[6] or row[7]:
        return "P%02X%02X" % (row[6], row[7])
    return "fault row $%02X, no P-code" % row[0]


def fault_bits(data, table, ram=None, bases=None):
    """Bitmap byte name -> bit -> image-local DTC; omit ambiguous mappings.

    With `ram` (Z offset -> name) the byte at FaultSet00/FaultMem00 + offset is named by the
    image's own RAM annotation, so a byte carrying another name (FaultSet12 at offset 5 on the
    128 KiB images) gets the rows of its real offset. `bases` ("FaultSet"/"FaultMem" -> Z offset,
    normally from resolve_fault_layout) overrides the positions of FaultSet00/FaultMem00 in `ram`.
    A byte without a RAM name is FaultSetNN / FaultMemNN by offset."""
    start, count = table
    candidates = collections.defaultdict(list)
    for r in range(count):
        address = start + FAULT_ROW_SIZE * r
        row = data[address:address + FAULT_ROW_SIZE]
        if (len(row) != FAULT_ROW_SIZE or row[0] != r
                or bin(row[4]).count("1") != 1 or row[5] >= FAULT_BITMAP_BYTES):
            continue
        candidates[(row[5], row[4].bit_length() - 1)].append(fault_row_code(data, address, table))
    if bases is None:
        bases = {}
        for off, n in (ram or {}).items():
            if n in ("FaultSet00", "FaultMem00"):
                bases[n[:8]] = off

    def byte_name(arr, offset):
        if arr in bases:
            n = (ram or {}).get(bases[arr] + offset)
            if isinstance(n, str) and n:
                return n
        return "%s%02X" % (arr, offset)

    out = collections.defaultdict(dict)
    for (offset, bit), codes in candidates.items():
        if len(codes) != 1:
            continue
        for arr in ("FaultSet", "FaultMem"):
            out[byte_name(arr, offset)][str(bit)] = codes[0]
    return out

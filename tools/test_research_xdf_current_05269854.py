#!/usr/bin/env python3
"""Current checks of the 05269854 research XDFs (read-only; run after tools/build.py).

What is checked, in order:
1. The pinned research inputs are unchanged: the published xdf/05269854.xdf (37 entries), the hand-curated
   candidate docs/research/05269854-curated-candidate.xdf and the CAL-DISCOVERY-24 geometry manifest.
2. The manifest corrections (docs/en/05269854-calibration-discovery-24-geometry-corrections.json) belong to
   that manifest, and each corrected table is one that annotations/xdf_limits.json says the firmware reads
   signed with a range that includes negative values (the only kind of correction recorded so far).
3. The generated candidate docs/research/05269854-generated-candidate.xdf is exactly what tools/xdf.py
   writes for build/05269854.bin today (annotations, units, entry limits). After any change to the
   annotations or to xdf.py, regenerate it with
       python3 tools/xdf.py build/05269854.bin docs/research/05269854-generated-candidate.xdf
4. The generated candidate passes the full research geometry check (manifest with its corrections), the
   structural envelope check and xdfcheck against build/05269854.bin.

This replaces tools/test_research_xdf_identity_05269854.py for day-to-day use: that test records the
state of 2026-12-12 and needs a generated candidate of that day which was never committed.

    python3 tools/build.py && python3 tools/test_research_xdf_current_05269854.py
"""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from research_xdf_geometry_05269854 import CORRECTIONS, MANIFEST, load_manifest  # noqa: E402
from research_xdf_full_geometry_05269854 import BASE, check  # noqa: E402

PINNED = {
    "xdf/05269854.xdf": "95009d634b8a7d3b9b480c3eaf80d45f25aebcd32f473e9c25d60d08b0d1043b",
    "docs/research/05269854-curated-candidate.xdf": "335a0922a360dfa05a284bed586a1c500a794646eee898c90eb74ee515f6f0b8",
    "docs/en/05269854-calibration-discovery-24-geometry.json": "5eb3fd7355cf55c90aade1cfc31db3e199dd9991855d007412b7fdc7780dbe7e",
}
GENERATED = ROOT / "docs/research/05269854-generated-candidate.xdf"
ROM = ROOT / "build/05269854.bin"
ROM_SHA = "aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38"


def main():
    failures, done = [], []

    def ok(name, cond, detail=""):
        (done if cond else failures).append(name + ("" if cond or not detail else ": " + detail))

    for rel, sha in PINNED.items():
        ok("pinned " + rel, hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == sha)
    rom = ROM.read_bytes()
    ok("build/05269854.bin is the stock image", hashlib.sha256(rom).hexdigest() == ROM_SHA, "run tools/build.py first")

    try:
        manifest = load_manifest(MANIFEST, CORRECTIONS)
        ok("corrections belong to the manifest and replace the recorded values", True)
    except (ValueError, KeyError) as exc:
        manifest = None
        ok("corrections belong to the manifest and replace the recorded values", False, str(exc))
    limits = json.loads((ROOT / "annotations/xdf_limits.json").read_text())["auto"].get("05269854", {})
    for k in json.loads(CORRECTIONS.read_text())["corrections"]:
        lim = limits.get(k["title"], {})
        ok("correction %s %s: read signed, range with negative values" % (k["table"], k["title"]),
           k["field"] == "typeFlags" and k["to"] == 1 and lim.get("signed") is True and lim.get("low", 0) < 0)

    with tempfile.TemporaryDirectory() as t:
        img = Path(t) / "05269854.bin"
        img.write_bytes(rom)
        out = Path(t) / "05269854.xdf"
        r = subprocess.run([sys.executable, str(ROOT / "tools/xdf.py"), str(img), str(out)], capture_output=True, text=True)
        same = r.returncode == 0 and out.read_bytes() == GENERATED.read_bytes()
        ok("generated candidate equals tools/xdf.py output", same,
           "regenerate: python3 tools/xdf.py build/05269854.bin docs/research/05269854-generated-candidate.xdf")

    if manifest is not None:
        layout = json.loads((BASE / "05269854-calibration-discovery-21-layout.json").read_text(encoding="utf-8"))
        res = check(ET.parse(GENERATED).getroot(), manifest, layout, rom)
        ok("full research geometry (corrected manifest)", res["pass"],
           json.dumps({"errors": res["ordinary"]["errors"], "missing": res["ordinary"]["missing"],
                       "other": res["condition_list"]["errors"]}))
    r = subprocess.run([sys.executable, str(ROOT / "tools/research_xdf_envelope_05269854.py"), str(GENERATED)],
                       capture_output=True, text=True)
    ok("structural envelope", r.returncode == 0, r.stdout[-300:])
    r = subprocess.run([sys.executable, str(ROOT / "tools/xdfcheck.py"), str(ROM), str(GENERATED)], capture_output=True, text=True)
    last = (r.stdout.strip().splitlines() or [""])[-1]
    ok("xdfcheck", r.returncode == 0 and " 0 errors" in last, last)

    for name in done:
        print("ok    " + name)
    for name in failures:
        print("FAIL  " + name)
    print("%d/%d passed" % (len(done), len(done) + len(failures)))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())

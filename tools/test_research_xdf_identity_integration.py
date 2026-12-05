"""Pinned actual-file comparison and standalone ledger publication tests."""
import argparse
import copy
import json
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET
from research_xdf_identity import items, publish, seed_ledger, assign, check


def verify(seed_path, canonical, legacy, integrated, ledger_path):
    seed = seed_ledger(seed_path)
    a, b = ET.parse(legacy), ET.parse(integrated)
    old, new = items(a.getroot()), items(b.getroot())
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    assert len(old) == len(new) == len(ledger["entries"]) == 424
    assert set(old) == set(new) == set(ledger["entries"])
    assert assign(ledger, new, seed) == ledger
    for key, (node, uid, sig) in new.items():
        assert uid == ledger["entries"][key]["id"] and sig == old[key][2]
    for baseline in (seed_path, canonical):
        for key, (_, uid, _) in items(ET.parse(baseline).getroot()).items():
            assert new[key][1] == uid
    # Only top-level item IDs are allowed to differ, including XML text and all child attributes.
    for key, (node, uid, sig) in new.items():
        node.set("uniqueid", old[key][0].get("uniqueid"))
    assert ET.tostring(a.getroot()) == ET.tostring(b.getroot())
    checks = ["424 unique IDs", "37 canonical and 121 curated IDs retained", "all non-ID XML unchanged"]
    with tempfile.TemporaryDirectory() as directory:
        d = Path(directory)
        reg, out, raw = d / "ledger.json", d / "result.xdf", d / "raw.xdf"
        raw.write_bytes(legacy.read_bytes())
        publish(raw, out, reg, seed_path, True)
        assert out.read_bytes() == integrated.read_bytes()
        assert reg.read_bytes() == ledger_path.read_bytes()
        assert not raw.exists()
        raw.write_bytes(legacy.read_bytes())
        checks.append("explicit initialization matches actual output without scratch alias")
        # File-level failure cases must leave ledger and published output unchanged.
        def reject(name, **kwargs):
            before = reg.read_bytes() if reg.exists() else None
            expected = kwargs.get("output", d / "negative.xdf")
            prior = expected.read_bytes() if expected.exists() else None
            args = dict(generated=raw, output=expected, ledger_path=reg, seed_path=seed_path, initialize=False)
            args.update(kwargs)
            try:
                publish(**args)
            except (ValueError, OSError, TypeError, KeyError):
                pass
            else:
                raise AssertionError(name)
            assert (reg.read_bytes() if reg.exists() else None) == before
            assert (expected.read_bytes() if expected.exists() else None) == prior
            checks.append(name)
        reject("existing output not overwritten", output=out)
        reject("existing ledger not initialized again", initialize=True)
        reject("absent ledger not silently initialized", ledger_path=d / "absent.json")
        lock = reg.with_name(reg.name + ".lock")
        lock.touch()
        reject("concurrent ledger lock rejected")
        assert lock.exists()
        lock.unlink()
        good = reg.read_bytes()
        reg.write_text('{"profile":1,"profile":2}', encoding="utf-8")
        reject("duplicate JSON keys rejected")
        reg.write_bytes(good)
        bad = json.loads(good)
        key = next(iter(seed["entries"]))
        bad["entries"][key]["signature"] = "0" * 64
        reg.write_text(json.dumps(bad), encoding="utf-8")
        reject("seed reservation tampering rejected")
        reg.write_bytes(good)
        wrong = d / "wrong-seed.xdf"
        wrong.write_bytes(seed_path.read_bytes() + b"\n")
        reject("unpinned seed rejected", seed_path=wrong)
        changed = ET.parse(legacy)
        key = next(iter(seed["entries"]))
        node = items(changed.getroot())[key][0]
        next(node.iter("EMBEDDEDDATA")).set("mmedelementsizebits", "16")
        changed.write(raw, encoding="utf-8", xml_declaration=True)
        reject("same-identity metadata drift rejected")
        raw.write_bytes(legacy.read_bytes())
        # Retire and reactivate a non-seed item in the in-memory model.
        current = items(ET.parse(raw).getroot())
        removed = next(k for k in current if k not in seed["entries"])
        reduced = dict(current)
        del reduced[removed]
        retired = assign(ledger, reduced, seed)
        assert not retired["entries"][removed]["active"]
        assert retired["entries"][removed]["id"] == ledger["entries"][removed]["id"]
        assert assign(retired, current, seed) == ledger
        checks.append("retired reservation retained and restored")
        assert check(out, reg, seed_path) == 424
        assert reg.read_bytes() == good
        checks.append("read-only check matches all IDs")
        # A unique but incorrect ID is not caught by ordinary XML uniqueness checks.
        changed = ET.parse(out)
        next(iter(items(changed.getroot()).values()))[0].set("uniqueid", "0xFFFF")
        wrong_id = d / "wrong-id.xdf"
        changed.write(wrong_id, encoding="utf-8", xml_declaration=True)
        for name, candidate in (("wrong unique ID rejected", wrong_id),
                                ("legacy sequential IDs rejected", legacy)):
            try:
                check(candidate, reg, seed_path)
            except ValueError:
                pass
            else:
                raise AssertionError(name)
            assert reg.read_bytes() == good
            checks.append(name)
        changed = ET.parse(out)
        changed.getroot().remove(next(iter(items(changed.getroot()).values()))[0])
        incomplete = d / "incomplete.xdf"
        changed.write(incomplete, encoding="utf-8", xml_declaration=True)
        try:
            check(incomplete, reg, seed_path)
        except ValueError:
            pass
        else:
            raise AssertionError("missing active identity accepted")
        assert reg.read_bytes() == good
        checks.append("missing active identity rejected")
    print(json.dumps({"pass": True, "checks": checks, "count": len(checks)}, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("seed", "canonical", "legacy", "integrated", "ledger"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    verify(args.seed, args.canonical, args.legacy, args.integrated, args.ledger)

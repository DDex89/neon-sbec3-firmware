"""Research-only persistent XDF item identities; no calibration value edits."""
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET

PROFILE = "05269854-research-identity-v1"
SEED_SHA256 = "335a0922a360dfa05a284bed586a1c500a794646eee898c90eb74ee515f6f0b8"
KEY = re.compile(r"^(?:XDF(?:TABLE|CONSTANT):[0-9A-F]{5}|XDFFLAG:[0-9A-F]{5}:[0-9A-F]{2})$")
HASH = re.compile(r"^[0-9a-f]{64}$")


def items(root):
    result, seen = {}, set()
    for node in root:
        if node.tag not in ("XDFTABLE", "XDFCONSTANT", "XDFFLAG"):
            continue
        uid = int(node.get("uniqueid"), 0)
        if uid <= 0 or uid in seen:
            raise ValueError("invalid or duplicate source ID")
        seen.add(uid)
        axes = node.findall("XDFAXIS") if node.tag == "XDFTABLE" else [node]
        primary = [a for a in axes if a.get("id") == "z"] if node.tag == "XDFTABLE" else axes
        if len(primary) != 1 or len(primary[0].findall("EMBEDDEDDATA")) != 1:
            raise ValueError("ambiguous item storage")
        address = int(primary[0].find("EMBEDDEDDATA").get("mmedaddress"), 0)
        if not 0 <= address < 131072:
            raise ValueError("item outside profile")
        key = f"{node.tag}:{address:05X}"
        if node.tag == "XDFFLAG":
            mask = int(node.findtext("mask"), 0)
            if not 1 <= mask <= 255:
                raise ValueError("invalid byte mask")
            key += f":{mask:02X}"
        if key in result:
            raise ValueError("duplicate item identity")
        embedded = [(a.get("id", "value"), sorted(e.attrib.items()))
                    for a in axes for e in a.findall("EMBEDDEDDATA")]
        signature = json.dumps([sorted(embedded), [sorted(m.attrib.items()) for m in node.iter("MATH")]],
                               separators=(",", ":"))
        result[key] = (node, uid, hashlib.sha256(signature.encode()).hexdigest())
    if not result:
        raise ValueError("empty XDF item inventory")
    return result


def validate(ledger):
    if (not isinstance(ledger, dict) or set(ledger) != {"profile", "seed", "entries", "high_water"}
            or ledger["profile"] != PROFILE or ledger["seed"] != SEED_SHA256):
        raise ValueError("invalid ledger profile or schema")
    seen = set()
    if not isinstance(ledger["entries"], dict):
        raise ValueError("invalid entries")
    for key, entry in ledger["entries"].items():
        if (not KEY.fullmatch(key) or int(key.split(":")[1], 16) >= 131072
                or (key.startswith("XDFFLAG:") and int(key.split(":")[2], 16) == 0)):
            raise ValueError("invalid ledger key")
        if (not isinstance(entry, dict) or set(entry) != {"id", "signature", "active"}
                or type(entry["id"]) is not int or entry["id"] <= 0 or entry["id"] in seen
                or type(entry["active"]) is not bool or not isinstance(entry["signature"], str)
                or not HASH.fullmatch(entry["signature"])):
            raise ValueError("invalid or duplicate ledger record")
        seen.add(entry["id"])
    if type(ledger["high_water"]) is not int or ledger["high_water"] != max(seen, default=0):
        raise ValueError("invalid high-water mark")
    return ledger


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON field")
        result[key] = value
    return result


def seed_ledger(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SEED_SHA256:
        raise ValueError("curated seed hash mismatch")
    seed = items(ET.fromstring(raw))
    return validate({"profile": PROFILE, "seed": SEED_SHA256, "high_water": max(v[1] for v in seed.values()),
                     "entries": {k: {"id": v[1], "signature": v[2], "active": True} for k, v in seed.items()}})


def assign(ledger, current, seed):
    validate(ledger)
    ledger = json.loads(json.dumps(ledger))
    entries = ledger["entries"]
    for key, record in seed["entries"].items():
        if key not in entries or any(entries[key][f] != record[f] for f in ("id", "signature")):
            raise ValueError("curated identity reservation changed")
    for key, record in entries.items():
        if key in current and current[key][2] != record["signature"]:
            raise ValueError("same-key geometry or formula changed: " + key)
        record["active"] = key in current
    for key in sorted(set(current) - set(entries)):
        ledger["high_water"] += 1
        entries[key] = {"id": ledger["high_water"], "signature": current[key][2], "active": True}
    return validate(ledger)


def distinct_publication_paths(generated, output, ledger_path, seed_path):
    """Prevent accidental reuse of a source file as a publication destination."""
    paths = [Path(p) for p in (generated, output, ledger_path, seed_path)]
    for i, a in enumerate(paths):
        for b in paths[i + 1:]:
            if a.resolve() == b.resolve() or (a.exists() and b.exists() and a.samefile(b)):
                raise ValueError("publication paths must identify distinct files")


def publish(generated, output, ledger_path, seed_path, initialize):
    """Commit reservations before exclusive publication of scratch XML.

    Individual file updates are atomic; the two files are not a transaction.
    A failed output publication can leave harmless reserved IDs. A stale lock
    after process death requires inspection, not automatic deletion.
    """
    generated, output, ledger_path, seed_path = map(Path, (generated, output, ledger_path, seed_path))
    distinct_publication_paths(generated, output, ledger_path, seed_path)
    if output == ledger_path or output.exists():
        raise ValueError("output already exists or conflicts with ledger")
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    lock = ledger_path.with_name(ledger_path.name + ".lock")
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)
    temp = None
    try:
        if initialize == ledger_path.exists():
            raise ValueError("initialize requires absent ledger; reuse requires existing ledger")
        seed = seed_ledger(seed_path)
        ledger = seed if initialize else json.loads(ledger_path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
        tree = ET.parse(generated)
        current = items(tree.getroot())
        if initialize and not set(seed["entries"]) <= current.keys():
            raise ValueError("initial XDF misses curated identities")
        updated = assign(ledger, current, seed)
        for key, (node, _, _) in current.items():
            node.set("uniqueid", "0x%X" % updated["entries"][key]["id"])
        items(tree.getroot())  # verify resulting source IDs remain unique
        tree.write(generated, encoding="utf-8", xml_declaration=True)
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=ledger_path.parent, delete=False) as f:
            temp = Path(f.name)
            json.dump(updated, f, sort_keys=True, indent=2)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        if initialize:
            os.link(temp, ledger_path)
        else:
            os.replace(temp, ledger_path)
        os.link(generated, output)  # never overwrite an existing output
        generated.unlink()  # remove scratch alias before returning
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)
        lock.unlink()


def check(generated, ledger_path, seed_path):
    """Read-only identity verification against the exact saved ledger."""
    generated, ledger_path, seed_path = map(Path, (generated, ledger_path, seed_path))
    seed = seed_ledger(seed_path)
    ledger = validate(json.loads(ledger_path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields))
    current = items(ET.parse(generated).getroot())
    if assign(ledger, current, seed) != ledger:
        raise ValueError("XDF identity inventory does not match saved ledger")
    if any(uid != ledger["entries"][key]["id"] for key, (_, uid, _) in current.items()):
        raise ValueError("XDF item ID does not match saved ledger")
    return len(current)

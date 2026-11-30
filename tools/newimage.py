#!/usr/bin/env python3
"""From a new ECU dump to annotated source and a TunerPro XDF, without touching the repository.

    python3 tools/newimage.py my_ecu.bin                    # work folder out/newimage/<name>/
    python3 tools/newimage.py my_ecu.bin --name 05269854    # file name to use for the image
    python3 tools/newimage.py my_ecu.bin --via 04887050     # choose the closer family yourself

Steps, all in a copy of the repository under the work folder (the repository is only read):

1. tools/dumpcheck.py identifies the dump. With identical code to a stock image the hand
   annotations of that family apply (port.py --hand). Otherwise the shift-tolerant comparison
   picks the closest stock image, which fills what the reference leaves open (port.py --via);
   a 256 KiB dump is carried over from the reference image alone, as the stock 256 KiB images are.
2. tools/port.py carries the annotations of the reference image 05293190AC (and of the closer
   image) over to the dump.
3. tools/gen_source.py writes the annotated source, tools/build.py assembles it and checks that
   it is byte-identical to the dump.
4. tools/xdf.py writes the XDF.

Results in the work folder: <name>.xdf, src/ (source), annotations/ (the carried-over set, ready for
annotations/ports/<name>/ once accepted), dumpcheck.txt/.json, port.json (match statistics) and
README.txt with the outcome. Adding the image to the repository (roms/, annotations/ports/,
tools/variants.json, xdf/) is a separate decision and is not done here.

The image name is the --name argument, else the part number from the image header, else the
dump's file name.
"""
import argparse, hashlib, json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COPY = ("tools", "annotations", "roms", "xdf", "third_party")
REFERENCE = "05293190AC"


def run(cmd, cwd, log):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    log.write("$ %s\n%s%s\n" % (" ".join(cmd), p.stdout, p.stderr))
    if p.returncode:
        sys.exit("failed: %s (see %s)\n%s" % (" ".join(cmd), log.name, (p.stderr or p.stdout)[-1500:]))
    return p.stdout


def image_name(dump, path, name):
    if name:
        return name
    hdr = (dump[0x202] << 8) | dump[0x203]
    if hdr + 6 <= len(dump):
        pn = "".join("%02X" % b for b in dump[hdr:hdr + 4])
        rev = "".join(chr(b) for b in dump[hdr + 4:hdr + 6] if 0x41 <= b <= 0x5A)
        if re.fullmatch(r"\d{8}", pn):
            return pn + rev
    return re.sub(r"[^0-9A-Za-z_-]", "_", os.path.splitext(os.path.basename(path))[0])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dump")
    ap.add_argument("--name", help="name for the image (default: part number from the header)")
    ap.add_argument("--via", help="closer stock image to fill gaps from (default: chosen by dumpcheck)")
    ap.add_argument("--out", default=os.path.join(ROOT, "out", "newimage"), help="parent of the work folder")
    ap.add_argument("--exclude", default="", help="stock images (comma separated) left out of the identification, "
                    "to try the tool on a stock image as if it were unknown; they stay available to port.py")
    a = ap.parse_args()

    dump = open(a.dump, "rb").read()
    if len(dump) not in (0x20000, 0x40000):
        sys.exit("%s: %d bytes, not a 128 KiB or 256 KiB image" % (a.dump, len(dump)))
    name = image_name(dump, a.dump, a.name)
    work = os.path.join(os.path.abspath(a.out), name)
    repo = os.path.join(work, "repo")
    stock = {os.path.splitext(f)[0] for f in os.listdir(os.path.join(ROOT, "roms")) if f.endswith(".bin")}
    if name in stock:
        sys.exit("%s is the name of a stock image: give the dump another --name" % name)
    if os.path.exists(work):
        shutil.rmtree(work)
    os.makedirs(work)
    for d in COPY:
        shutil.copytree(os.path.join(ROOT, d), os.path.join(repo, d),
                        ignore=shutil.ignore_patterns("__pycache__"))
    img = os.path.join(repo, "roms", name + ".bin")
    open(img, "wb").write(dump)
    log = open(os.path.join(work, "log.txt"), "w")
    py = [sys.executable]

    # 1. identify
    ids = os.path.join(work, "identify_roms")
    os.makedirs(ids)
    skip = {x.strip() for x in a.exclude.split(",") if x.strip()}
    for pn in sorted(stock - skip):
        shutil.copy(os.path.join(ROOT, "roms", pn + ".bin"), ids)
    rep = run(py + ["tools/dumpcheck.py", img, "--roms", ids, "--json", os.path.join(work, "dumpcheck.json")],
              repo, log)
    shutil.rmtree(ids)
    open(os.path.join(work, "dumpcheck.txt"), "w").write(rep)
    dc = json.load(open(os.path.join(work, "dumpcheck.json")))
    best = dc["matches"][0] if dc.get("matches") else None
    same_code = bool(best) and not best["differs"]["code"] and not best["differs"]["vectors"]
    sys.path.insert(0, os.path.join(repo, "tools"))
    import port
    port_args, why = [], ""
    if same_code:
        if best["image"] in port.HAND:
            port_args += ["--hand", best["image"]]
        via = a.via or port.VIA.get(best["image"])
        why = "code identical to %s" % best["image"]
    elif a.via:
        via, why = a.via, "closer image given with --via"
    elif len(dump) == 0x40000:
        via, why = None, "256 KiB: carried over from the reference alone"
    else:
        via = dc["deep"][0]["image"] if dc.get("deep") else None
        why = "closest by the shift-tolerant comparison (score %.1f%%)" % dc["deep"][0]["score"] if via else ""
    if via == REFERENCE:
        via = None
    if via:
        port_args += ["--via", via]

    # 2. carry the annotations over
    out = run(py + ["tools/port.py", img] + port_args, repo, log)
    stats = json.load(open(os.path.join(repo, "annotations", "ports", name, "stats.json")))
    json.dump(dict(stats, port_args=port_args, reason=why), open(os.path.join(work, "port.json"), "w"), indent=1)

    # 3. source and byte-identical rebuild
    variants_p = os.path.join(repo, "tools", "variants.json")
    variants = json.load(open(variants_p))
    variants[name] = dict(size=len(dump), sha256=hashlib.sha256(dump).hexdigest(),
                          description="new dump (tools/newimage.py)")
    json.dump(variants, open(variants_p, "w"), indent=1)
    run(py + ["tools/gen_source.py", img, os.path.join("src", name)], repo, log)
    built = run(py + ["tools/build.py", name], repo, log)
    identical = "byte-identical" in built

    # 4. XDF
    xdf_out = run(py + ["tools/xdf.py", img, os.path.join(work, name + ".xdf")], repo, log)

    shutil.copytree(os.path.join(repo, "src", name), os.path.join(work, "src"))
    shutil.copytree(os.path.join(repo, "annotations", "ports", name), os.path.join(work, "annotations"))
    shutil.rmtree(repo)
    lines = [
        "Image %s (%s), sha256 %s" % (name, os.path.basename(a.dump), hashlib.sha256(dump).hexdigest()),
        "Part number in header: %s, checksum %s" % (dc.get("part"), "OK" if dc.get("checksum_ok") else "WRONG"),
        "Best address-for-address match: %s (family %s)%s" % (
            best["image"], best["family"], ", identical code" if same_code else "") if best else "No match",
        "Carried over from %s%s; %s" % (REFERENCE, " via " + via if via else "", why),
        "Routines matched: %d of %d; instructions mapped: %d of %d" % (
            stats["routines_matched"], stats["routines_ref"], stats["instructions_mapped"], stats["instructions_ref"]),
        "Labels %s, RAM names %s, tables %s, scalars %s" % (stats["labels"], stats["ram"], stats["tables"], stats["scalars"]),
        "Source rebuild: %s" % ("byte-identical" if identical else "MISMATCH"),
        "XDF: " + xdf_out.strip(),
    ]
    open(os.path.join(work, "README.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print("Work folder: %s" % work)
    if not identical:
        sys.exit(1)


if __name__ == "__main__":
    main()

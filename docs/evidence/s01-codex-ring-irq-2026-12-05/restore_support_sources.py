#!/usr/bin/env python3
"""Recreate the exact historical CRLF source files in a disposable replay folder."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

def git_blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stock", required=True, type=Path, help="local Stock Git checkout containing the pinned revision")
    ap.add_argument("--root", required=True, type=Path, help="disposable copy of this evidence directory")
    args = ap.parse_args()
    root = args.root.resolve()
    if not root.is_dir() or (root / ".git").exists():
        raise SystemExit("use an existing disposable evidence directory, not a Git worktree root")
    manifest = json.loads(Path(__file__).with_name("SOURCE_RESTORE.json").read_text(encoding="utf-8"))
    pin = manifest["revision"]
    verified = []
    for row in manifest["sources"]:
        path = (root / row["archivePath"]).resolve()
        if not path.is_relative_to(root):
            raise SystemExit("invalid destination")
        data = subprocess.check_output(["git", "-C", str(args.stock), "show", pin + ":" + row["gitPath"]])
        if git_blob(data) != row["lfBlob"] or b"\r\n" in data:
            raise SystemExit("unexpected source identity: " + row["gitPath"])
        original = data.replace(b"\n", b"\r\n")
        if (len(original) != row["archiveSize"] or
                hashlib.sha256(original).hexdigest() != row["archiveSha256"] or
                git_blob(original) != row["archiveBlob"]):
            raise SystemExit("archive identity mismatch: " + row["archivePath"])
        if path.exists() and path.read_bytes() != original:
            raise SystemExit("refusing to replace a different file: " + str(path))
        verified.append((path, original))
    for path, data in verified:
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.write_bytes(data)
        if path.read_bytes() != data:
            raise SystemExit("readback mismatch: " + str(path))
    print(f"PASS {len(verified)}/{len(manifest['sources'])} exact archived source files")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

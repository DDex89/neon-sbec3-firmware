#!/usr/bin/env python3
"""Read-only host allocation regression; synthetic bytes, no CPU instruction execution."""
import argparse
import hashlib
import json
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

PIN = "804af3afbc053940aba680dd3c234df2c558ce55"
SOURCES = {
    "cpu16.py": "9da4a5068bda97cd35f7b0f7556c166edeee2085",
    "cpu16_isa.json": "7cc7427ae08bd042e4ec007aab8f3458257d5742",
    "cpu16sim.py": "6d3b53e241085d4f686af59a06cb5a3c05315d37",
    "cpu16frames.py": "2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7",
}


def blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def snapshot(repo, dest):
    evidence = {}
    for name, expected in SOURCES.items():
        data = subprocess.check_output(
            ["git", "-C", str(repo), "show", f"{PIN}:tools/{name}"])
        if blob(data) != expected:
            raise ValueError("source blob mismatch: " + name)
        (dest / name).write_bytes(data)
        evidence[name] = {"blob": expected, "sha256": hashlib.sha256(data).hexdigest()}
    return evidence


def check_pair(left, right):
    checks = {}
    first_image = bytearray(b"\x11" * 64)
    second_image = bytearray(b"\x22" * 64)
    a, b = left(first_image), right(second_image)
    checks["distinct_objects"] = a is not b
    checks["distinct_memory"] = a.mem is not b.mem
    checks["distinct_access_sets"] = a.reads is not b.reads and a.writes is not b.writes
    first_image[0] = 0x33
    checks["input_copy"] = a.mem[0] == 0x11 and b.mem[0] == 0x22
    checks["initial_registers"] = a.a == b.a == a.steps == b.steps == 0
    checks["initial_access_sets"] = not (a.reads or a.writes or b.reads or b.writes)
    # Host array probes only; no instruction, peripheral or ECU access.
    a.mem[-1] = 0x44
    a.a = 0x55
    a.reads.add(1)
    a.writes.add(2)
    checks["left_to_right_memory"] = b.mem[-1] == 0
    checks["left_to_right_register"] = b.a == 0
    checks["left_to_right_access_sets"] = not (b.reads or b.writes)
    b.mem[-2] = 0x66
    b.a = 0x77
    b.reads.add(3)
    b.writes.add(4)
    checks["right_to_left_memory"] = a.mem[-2] == 0 and a.mem[-1] == 0x44
    checks["right_to_left_register"] = a.a == 0x55
    checks["right_to_left_access_sets"] = a.reads == {1} and a.writes == {2}
    fresh = left(bytes(64))
    checks["fresh_memory"] = fresh.mem is not a.mem and fresh.mem is not b.mem and not any(fresh.mem)
    checks["fresh_registers"] = fresh.a == fresh.steps == 0
    checks["fresh_access_sets"] = not (fresh.reads or fresh.writes)
    checks["no_cpu_steps"] = a.steps == b.steps == fresh.steps == 0
    return checks


def results(classes):
    return {a.__name__ + "/" + b.__name__: check_pair(a, b)
            for a in classes for b in classes}


def summarize(cases):
    return {"checks": cases, "passed": sum(sum(row.values()) for row in cases.values()),
            "total": sum(len(row) for row in cases.values()), "cpu_instructions_executed": 0}


def host_self_test():
    class Good:
        def __init__(self, image):
            self.mem = bytearray(image) + bytearray(16)
            self.a = self.steps = 0
            self.reads, self.writes = set(), set()

    class Good2(Good):
        pass

    class Shared(Good):
        mem_shared = bytearray(80)

        def __init__(self, image):
            super().__init__(image)
            self.mem = self.mem_shared
            self.mem[:len(image)] = image

    positive = summarize(results((Good, Good2)))
    negative = check_pair(Shared, Shared)
    detected = not negative["distinct_memory"] and not negative["left_to_right_memory"]
    report = {"scope": "synthetic harness self-test only", "positive": positive,
              "shared_memory_negative_detected": detected}
    return report, positive["passed"] == positive["total"] and detected


def model_worker(source_dir):
    sys.path.insert(0, str(source_dir))
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    return summarize(results((CPU, RawFrameCPU)))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--self-test", action="store_true")
    mode.add_argument("--stock", type=Path)
    mode.add_argument("--worker", type=Path)
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()
    if args.self_test:
        report, ok = host_self_test()
    elif args.worker:
        report = model_worker(args.worker)
        ok = report["passed"] == report["total"]
    else:
        report = {"scope": "pinned CPU constructor allocation only; synthetic bytes",
                  "stock_commit": PIN, "python": sys.version, "platform": platform.platform(),
                  "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
        try:
            with tempfile.TemporaryDirectory(prefix="group03_alloc_") as tmp:
                dest = Path(tmp)
                report["sources"] = snapshot(args.stock, dest)
                p = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()),
                                    "--worker", str(dest)], capture_output=True, text=True, timeout=30)
                report["worker_returncode"] = p.returncode
                report["worker_stderr"] = p.stderr
                report["result"] = json.loads(p.stdout)
                ok = p.returncode == 0 and report["result"]["passed"] == report["result"]["total"]
                report["status"] = "PASS" if ok else "FAIL"
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            report.update(status="BLOCKED", error=str(exc))
            ok = False
    text = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    print(text, end="")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

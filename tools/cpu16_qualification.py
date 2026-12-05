#!/usr/bin/env python3
"""Run reproducible synthetic CPU16 regressions and write a per-opcode matrix."""
import argparse
from collections import Counter
import csv
import hashlib
import json
import platform
from pathlib import Path
import runpy
import subprocess
import sys
import time

from cpu16 import opcode_entries
from cpu16sim import CPU


ROOT = Path(__file__).resolve().parent
SUITES = (
    "cpu16_isa_inventory", "cpu16_system_regression", "cpu16frames",
    "cpu16_alu_regression", "cpu16_alu8_exhaustive", "cpu16_alu_forms_regression",
    "cpu16_memory_regression", "cpu16_rmw_halfcarry_regression",
    "cpu16_shift_mul_regression", "cpu16_division_reference_regression",
    "cpu16_register_transfer_regression", "cpu16_transfer_exchange_regression",
    "cpu16_gap_data_regression", "cpu16_dsp_state_regression",
    "cpu16_dsp_arithmetic_regression", "cpu16_dsp_conversion_regression",
    "cpu16_mac_regression", "cpu16_dsp_stack_regression",
)
INPUTS = ("cpu16.py", "cpu16_isa.json", "cpu16sim.py", "cpu16frames.py",
          "cpu16_timing_reference.json", Path(__file__).name)
FULL_CCR_FIXTURES = {"cpu16_memory_regression", "cpu16_alu_forms_regression"}


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def file_identity(path):
    data = path.read_bytes()
    blob = b"blob %d\0" % len(data) + data
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
            "git_blob": hashlib.sha1(blob, usedforsecurity=False).hexdigest()}


def trace_suite(suite, trace_path):
    completed, raised = Counter(), Counter()
    step = CPU.step

    def observe(cpu, pc):
        before = cpu.steps
        try:
            result = step(cpu, pc)
        except Exception:
            if cpu.steps != before:
                raised[cpu.ins.key] += 1
            raise
        if cpu.steps != before:
            completed[cpu.ins.key] += 1
        return result

    CPU.step = observe
    try:
        runpy.run_path(str(ROOT / f"{suite}.py"), run_name="__main__")
    finally:
        CPU.step = step
        write_json(trace_path, {"completed_steps": completed, "raised_steps": raised})


def timing_rules(isa):
    ref = json.loads((ROOT / "cpu16_timing_reference.json").read_text(encoding="utf-8"))
    lookup = {}

    def add(names, rule):
        for mn in names.split():
            if mn in lookup:
                raise ValueError(f"Duplicate CLT rule for {mn}")
            lookup[mn] = rule

    for clocks, names in ref["fixed"].items():
        add(names, {"value": int(clocks)})
    for rule in list(ref["by_mode"].values()) + list(ref["special"].values()):
        add(rule["mnemonics"], rule)
    if set(lookup) != {form["mn"] for form in isa.values()}:
        raise ValueError("CLT reference and ISA list different mnemonics")

    output = {}
    for key, form in isa.items():
        mn = form["mn"]
        rule = lookup[mn]
        mode = form["mode"].split(",")[0]
        if mn in {"MOVB", "MOVW"}:
            mode = "IXP" if "IXP" in mode else "EXT"
        value = rule["modes"][mode] if "modes" in rule else rule["value"]
        output[key] = (value, rule.get("status", "nominal reference"))
    return output


def run_suite(suite, output):
    trace_path = output / f"{suite}.trace.json"
    start = time.perf_counter()
    child = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--suite",
                            suite, "--trace", str(trace_path)], capture_output=True, check=False)
    elapsed = time.perf_counter() - start
    artifacts = {"trace": trace_path.name}
    for stream, data in (("stdout", child.stdout), ("stderr", child.stderr)):
        path = output / f"{suite}.{stream}.log"
        path.write_bytes(data)
        artifacts[stream] = path.name
    trace = json.loads(trace_path.read_text(encoding="utf-8")) if trace_path.exists() else {}
    record = {
        "suite": suite, "exit_code": child.returncode, "seconds": round(elapsed, 6),
        "artifacts": {
            k: {"name": file, **file_identity(output / file)}
            for k, file in artifacts.items() if (output / file).exists()
        },
        **trace,
    }
    print(f"{suite}: exit {child.returncode}, {elapsed:.3f} s", flush=True)
    return record


def write_matrix(output, suites):
    isa = opcode_entries()
    timing = timing_rules(isa)
    succeeded = [s for s in suites if s["exit_code"] == 0]
    inventory = next((s for s in succeeded if s["suite"] == "cpu16_isa_inventory"), {})
    counts = Counter()
    header = ("opcode", "mnemonic", "mode", "bytes", "decoder", "handler_dispatch",
              "semantic_evidence", "whole_ccr_compared", "suite_observations",
              "nominal_clt", "timing_status", "architecture_qualification")
    with (output / "opcodes.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        for key, spec in isa.items():
            observations = [
                (s["suite"], s["completed_steps"].get(key, 0), s["raised_steps"].get(key, 0))
                for s in succeeded if s["suite"] != "cpu16_isa_inventory"
                and (key in s["completed_steps"] or key in s["raised_steps"])
            ]
            covered = bool(observations)
            full_ccr = any(name in FULL_CCR_FIXTURES and completed for name, completed, _ in observations)
            dispatched = inventory.get("completed_steps", {}).get(key, 0) >= 2
            value, status = timing[key]
            writer.writerow((key, spec["mn"], spec["mode"], spec["size"],
                             "PASS vs bundled table" if inventory else "OPEN",
                             "PASS both frame modes" if dispatched else "OPEN",
                             "targeted suite observations" if covered else "OPEN",
                             "selected inputs" if full_ccr else "see suite assertions",
                             " ".join(f"{n}:{ok}/{err}" for n, ok, err in observations),
                             value, status, "OPEN"))
            counts["forms"] += 1
            counts["dispatch_pass"] += dispatched
            counts["targeted_suite_observations"] += covered
            counts["whole_ccr_compared"] += full_ccr
            counts["timing:" + status] += 1
    return dict(counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--suite", choices=SUITES, help=argparse.SUPPRESS)
    parser.add_argument("--trace", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.suite and args.trace:
        trace_suite(args.suite, args.trace)
        return 0
    if args.output is None:
        parser.error("--output is required")

    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    inputs = {name: file_identity(ROOT / name)
              for name in sorted(set(INPUTS) | {f"{s}.py" for s in SUITES})}
    suites = [run_suite(suite, output) for suite in SUITES]
    summary = write_matrix(output, suites)
    write_json(output / "manifest.json", {
        "schema_version": 1, "python": platform.python_version(),
        "implementation": platform.python_implementation(), "platform": platform.platform(),
        "inputs": inputs, "suites": suites, "matrix": summary,
        "notes": [
            "Step counts are observations, including overlap and caught policy stops.",
            "Successfully returned steps can include architectural outputs that a suite excludes from assertions.",
            "Each suite stdout records its own policy, exclusions and assertion scope.",
            "CLT references are separate from simulated and hardware timing.",
        ],
    })
    print(json.dumps(summary, sort_keys=True))
    return int(any(s["exit_code"] != 0 for s in suites))


if __name__ == "__main__":
    sys.exit(main())

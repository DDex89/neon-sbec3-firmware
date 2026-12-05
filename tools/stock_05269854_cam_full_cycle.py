"""Replay native cam learning from cold Reset with a long, constant-speed input."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

from stock_05269854_cam_learning_audit import (
    CAM_CORRECTION, CAM_EEPROM, CamBench, LAST_SAMPLE, MEASURE, PERMISSION, RELATION, SAMPLE,
    STABLE_COUNT,
)
from stock_05269854_eeprom_boundary_audit import BoundaryBench, device
from stock_05269854_eeprom_fault_audit import call
from stock_05269854_shutdown_audit import DEFAULT_PROFILE, FSYS, PN, PROFILE_SHA256, SHA256, Timeline, edges_from_profile
from stock_05269854_sri_audit import ADDRESS, DATA, FLAGS, QUEUE, SERVICE


def prepare(image, profile, seconds, coolant=0x25, rpm=800):
    cpu = CamBench(image)
    cycles = (seconds * rpm + 119) // 120
    degrees = 720 * cycles
    cpu.adc_in["$0314"] = coolant
    cpu.timeline = Timeline([(0, rpm), (degrees, rpm)], FSYS)
    pins, edges = edges_from_profile(profile, 1, 1, 0, cpu.timeline, 0, cycles)
    cpu.pin.update(pins)
    cpu.edges = [(clock + cpu.t0, pin, level, angle) for clock, pin, level, angle in edges]
    return cpu


def drive(cpu, seconds):
    assert not cpu.run(cpu.t0 + seconds * FSYS)


def check_accumulation(image):
    for stored in (0, 0xFF, 0x3E):
        contents = device()
        contents[CAM_EEPROM] = stored
        cpu = BoundaryBench(image, contents)
        # Supply the foreground predecessor and a representative pair of timer
        # inputs. Only stock instructions calculate the sample and set permission.
        cpu.ram_byte(0x588, 0x80)
        cpu.ram_word(0x306, 0x1900)
        cpu.ram_word(0x363, 0x99)
        cpu.ram_byte(0x333, 0xCE)
        cpu.ram_byte(0x10B, 0x13)
        cpu.ram_word(0x34C, 0)
        cpu.ram_byte(0x32B, 0x60)
        cpu.ram_byte(0x329, 0x61)
        cpu.ram_word(0x172, 0x0E9D)
        cpu.ram_byte(0x3A4, 0)
        cpu.tic[1] = 0x2900
        assert not cpu.ram_byte(PERMISSION) & 2 and not cpu.ram_byte(STABLE_COUNT)
        call(cpu, RELATION)
        assert cpu.ram_byte(PERMISSION) & 2
        for index in range(107):
            call(cpu, MEASURE)
            assert cpu.ram_byte(LAST_SAMPLE) == 0x3E
            assert cpu.ram_byte(STABLE_COUNT) == (index if stored != 0x3E else 0)
            assert bool(cpu.ram_byte(FLAGS) & 0x80) == (stored != 0x3E and index == 106)
        if stored == 0x3E:
            assert not cpu.programs
            continue
        assert (cpu.ram_word(ADDRESS), cpu.ram_byte(DATA)) == (CAM_EEPROM, 0x3E)
        call(cpu, SERVICE)
        call(cpu, SERVICE)
        call(cpu, QUEUE)
        assert cpu.programs == [(CAM_EEPROM, b"\x3E")] and cpu.verify_returns == [(0x3E5A, 0)]
        assert cpu.ram_byte(CAM_CORRECTION) == 0x3E
    print("Native CamCrankMeasure entry: initial 00/FF, one reference and 106 samples, "
          "then native write/verify/readback; existing 3E suppresses learning", flush=True)


def check_previous_sample(image):
    for previous, current, expected in ((0x3D, 0x3E, 0x3D),
                                        (0x6F, 0x70, 0x6F),
                                        (0x70, 0x6F, None)):
        cpu = CamBench(image)
        cpu.ram_byte(STABLE_COUNT, 105)
        cpu.ram_byte(LAST_SAMPLE, previous)
        cpu.d = current
        call(cpu, SAMPLE)
        assert cpu.ram_byte(STABLE_COUNT) == 106
        assert bool(cpu.ram_byte(FLAGS) & 0x80) == (expected is not None)
        if expected is None:
            assert cpu.cam_reports == 1 and not cpu.programs
            continue
        assert not cpu.cam_reports
        assert (cpu.ram_word(ADDRESS), cpu.ram_byte(DATA)) == (CAM_EEPROM, expected)
        call(cpu, SERVICE)
        call(cpu, SERVICE)
        call(cpu, QUEUE)
        assert cpu.programs == [(CAM_EEPROM, bytes((expected,)))]
        assert cpu.verify_returns == [(expected << 8 | 0x5A, 0)]
        assert cpu.ram_byte(CAM_CORRECTION) == expected
        restarted = BoundaryBench(image, cpu.eeprom)
        assert restarted.ram_byte(CAM_CORRECTION) == expected and not restarted.programs
    print("At count 106, the previous sample controls range and payload; the cold ROM reloads "
          "both accepted corrections.", flush=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=int, default=84)
    parser.add_argument("--rpm", type=int, default=800)
    parser.add_argument("--coolant", type=lambda s: int(s, 0), default=0x25)
    parser.add_argument("--elapsed-at", type=int, metavar="SECOND",
                        help="supply only the elapsed counter at this checkpoint")
    parser.add_argument("--accumulation", action="store_true",
                        help="test complete native routines with directed predecessor inputs")
    args = parser.parse_args()
    if args.seconds < 1 or args.rpm < 1 or not 0 <= args.coolant <= 0xFF:
        parser.error("positive seconds and rpm and a one-byte coolant input are required")
    if args.elapsed_at is not None and not 0 < args.elapsed_at < args.seconds:
        parser.error("--elapsed-at must be inside the run")
    image = (Path(__file__).resolve().parents[1] / "build" / f"{PN}.bin").read_bytes()
    raw = Path(DEFAULT_PROFILE).read_bytes()
    assert sha256(image).hexdigest() == SHA256 and sha256(raw).hexdigest() == PROFILE_SHA256
    profile = json.loads(raw)
    if args.accumulation:
        check_accumulation(image)
        check_previous_sample(image)
        return
    cpu = prepare(image, profile, args.seconds, args.coolant, args.rpm)
    milestones = set(range(1, args.seconds, 8)) | {args.seconds}
    if args.elapsed_at is not None:
        milestones.add(args.elapsed_at)
    for seconds in sorted(milestones):
        drive(cpu, seconds)
        if seconds == args.elapsed_at:
            assert not cpu.ram_byte(PERMISSION) & 2 and not cpu.ram_byte(STABLE_COUNT)
            cpu.ram_byte(0x10B, 0x13)
            print("Supplied elapsed foreground counter 13 at checkpoint", flush=True)
        controls = {
            "elapsed": 0x10B, "coolant": 0x333, "throttle": 0x316, "rpm_high": 0x306,
            "ref_period_high": 0x363, "previous_map": 0x329, "map": 0x32B,
            "option_31f": 0x31F, "fault_134": 0x134, "fault_137": 0x137,
            "fault_144": 0x144, "fault_145": 0x145,
        }
        print(seconds, {
            "permission": bool(cpu.ram_byte(PERMISSION) & 2),
            "stable_count": cpu.ram_byte(STABLE_COUNT),
            "controls": {name: cpu.ram_byte(address) for name, address in controls.items()},
            "samples": len(cpu.samples),
            "cam": cpu.ram_byte(CAM_CORRECTION),
            "programs": cpu.programs,
        }, flush=True)
        if cpu.ram_byte(CAM_CORRECTION) and any(a == CAM_EEPROM for a, _ in cpu.programs):
            break
    print("Captured cam samples:", cpu.samples[-4:], "readback:", cpu.verify_returns,
          "canceled:", cpu.cancel_reads, flush=True)


if __name__ == "__main__":
    main()

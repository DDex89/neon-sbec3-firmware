"""Replay native cam learning from cold Reset with a long, constant-speed input."""

from argparse import ArgumentParser
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from stock_05269854_cam_learning_audit import (
    CAM_CORRECTION, CAM_EEPROM, CamBench, LAST_SAMPLE, MEASURE, PERMISSION, RELATION, SAMPLE,
    STABLE_COUNT,
)
from stock_05269854_eeprom_boundary_audit import BoundaryBench, device
from stock_05269854_eeprom_fault_audit import call
from stock_05269854_shutdown_audit import (
    DEFAULT_PROFILE, FSYS, MAIN, PN, PROFILE_SHA256, SHA256, Timeline, edges_from_profile, finish,
)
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


def pending_correction(image, initial, correction, model=BoundaryBench):
    contents = device()
    contents[CAM_EEPROM] = initial
    pending = model(image, contents)
    # Selected IC1 inputs for the subsequent full-measurement controls.
    pending.ram_byte(PERMISSION, 2)
    pending.ram_byte(0x30C, 0)
    pending.ram_byte(0x31F, 0)
    pending.ram_word(0x363, 0x99)
    pending.ram_word(0x172, 0x0E9D)
    pending.ram_byte(0x3A4, 0)
    pending.tic[1] = 0x2900
    pending.ram_byte(STABLE_COUNT, 105)
    pending.ram_byte(LAST_SAMPLE, correction)
    pending.d = 0x3E
    call(pending, SAMPLE)
    assert (pending.ram_word(ADDRESS), pending.ram_byte(DATA)) == (CAM_EEPROM, correction)
    assert pending.ram_byte(FLAGS) & 0x80 and not pending.programs
    return pending


def check_eeprom_boundaries(image):
    correction = 0x3D
    for initial in (0, 0xFF):
        pending = pending_correction(image, initial, correction)
        assert BoundaryBench(image, pending.eeprom).ram_byte(CAM_CORRECTION) == initial

        saved = deepcopy(pending)
        call(saved, SERVICE)
        assert saved.programs == [(CAM_EEPROM, bytes((correction,)))]
        assert saved.ram_byte(CAM_CORRECTION) == initial and not saved.verify_returns
        assert BoundaryBench(image, saved.eeprom).ram_byte(CAM_CORRECTION) == correction
        delayed = deepcopy(saved)
        call(saved, SERVICE)
        assert saved.verify_returns == [(0x3D5A, 0)] and not saved.write_faults
        assert saved.ram_byte(CAM_CORRECTION) == initial
        assert BoundaryBench(image, saved.eeprom).ram_byte(CAM_CORRECTION) == correction
        call(saved, QUEUE)
        assert saved.ram_byte(CAM_CORRECTION) == correction

        lost = deepcopy(pending)
        lost.discard_program = True
        call(lost, SERVICE)
        call(lost, SERVICE)
        assert lost.verify_returns == [(initial << 8 | 0x5A, 0)] and lost.write_faults == 1
        call(lost, QUEUE)
        assert lost.ram_byte(CAM_CORRECTION) == lost.eeprom[CAM_EEPROM] == initial
        assert BoundaryBench(image, lost.eeprom).ram_byte(CAM_CORRECTION) == initial
        lost.discard_program = False
        call(lost, MEASURE)
        assert lost.ram_byte(FLAGS) & 0x80
        call(lost, SERVICE)
        call(lost, SERVICE)
        call(lost, QUEUE)
        assert lost.programs == [(CAM_EEPROM, bytes((correction,)))] * 2
        assert lost.verify_returns[-1] == (0x3D5A, 0)
        assert lost.ram_byte(CAM_CORRECTION) == correction

        delayed.timeout_verify = True
        call(delayed, SERVICE)
        assert delayed.verify_returns == [(0x0008, 1)] and delayed.write_faults == 1
        assert delayed.ram_byte(CAM_CORRECTION) == initial
        assert BoundaryBench(image, delayed.eeprom).ram_byte(CAM_CORRECTION) == correction
        delayed.timeout_verify = False
        call(delayed, QUEUE)
        assert delayed.ram_byte(CAM_CORRECTION) == correction
        assert delayed.programs == [(CAM_EEPROM, bytes((correction,)))]
        call(delayed, MEASURE)
        assert not delayed.ram_byte(FLAGS) & 0x80
    print("Cam EEPROM $000F: cold snapshots distinguish initial $00/$FF from programmed $3D.")
    print("A lost write accepts the next sample's retry; after a verify timeout, the queued "
          "read reloads the retained correction and suppresses further learning.")


class CamRestartBench(BoundaryBench):
    def __init__(self, image, eeprom):
        self.startup_cam = []
        super().__init__(image, eeprom)

    def step(self, pc):
        if pc in (0x0D04C, 0x0D050):
            self.startup_cam.append((pc, self.ram_byte(CAM_CORRECTION)))
        super().step(pc)


def check_warm_restart(image):
    cases = ((0, "verified"), (0, "awaiting verify"), (0, "verify timeout"),
             (0, "lost"), (0xFF, "lost"))
    for initial, outcome in cases:
        cpu = pending_correction(image, initial, 0x3D, CamRestartBench)
        cpu.discard_program = outcome == "lost"
        call(cpu, SERVICE)
        if outcome != "awaiting verify":
            cpu.timeout_verify = outcome == "verify timeout"
            call(cpu, SERVICE)
            cpu.timeout_verify = False
        if outcome in ("verified", "lost"):
            call(cpu, QUEUE)
        expected = initial if outcome == "lost" else 0x3D
        live_before_key_off = 0x3D if outcome == "verified" else initial
        assert cpu.write_faults == int(outcome in ("lost", "verify timeout"))
        assert cpu.ram_byte(CAM_CORRECTION) == live_before_key_off
        assert cpu.eeprom[CAM_EEPROM] == expected
        cpu.jump(MAIN)
        cpu.scenario, cpu.off = "early", True
        finish(cpu, retain_baro=True)
        assert cpu.counts["main calls"] == 8
        assert len(cpu.programs) == 1 and cpu.eeprom[CAM_EEPROM] == expected
        assert cpu.startup_cam == [(0x0D04C, 0), (0x0D050, initial),
                                   (0x0D04C, 0), (0x0D050, expected)]
        assert cpu.ram_byte(CAM_CORRECTION) == expected and not cpu.ram_byte(FLAGS) & 0x80
        assert not cpu.ram_byte(STABLE_COUNT) and not cpu.ram_byte(PERMISSION) & 2
        print(f"{outcome}, initial ${initial:02X}: live before key-off "
              f"${live_before_key_off:02X}, reloaded ${expected:02X}", flush=True)
    print("Warm key cycle: native EepromReadInit reloads programmed $3D or retained "
          "$00/$FF and clears the previous learning state.", flush=True)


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
        check_eeprom_boundaries(image)
        check_warm_restart(image)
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

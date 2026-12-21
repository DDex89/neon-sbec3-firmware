#!/usr/bin/env python3
"""Exercise the stock thermostat, idle-speed and steering-switch OBD callers."""

from dataclasses import dataclass

from stock_obd_caller_audit import CallerProbe, check_call
from stock_obd_monitor_audit import TCC_ENTRIES, read_calibration
from stock_obd_reset_retention_audit import CURRENT, bit, boot, decode, fault_rows, ram, stock_images


START_FLAGS = 0x06C7
CAM_CRANK_FLAGS = 0x06BC
ENGINE_RUNNING = 0x0774
SPEED_COUNT = 0x06C9
COUNT_3S = 0x0C3C
MAIN_COUNTER = 0x0C3D
START_DELAY = 0x0C40
RPM = 0x0C4C
IDLE_TARGET = 0x0300
IDLE_FLAGS = 0x065F
IDLE_TIMER = 0x0660
IDLE_DROP_COUNT = 0x0661
IDLE_RPM_REFERENCE = 0x0662
PSP_ON_COUNT = 0x0667
PSP_OFF_COUNT = 0x0668


@dataclass(frozen=True)
class Inputs:
    coolant: int
    start_coolant: int
    start_battery: int
    vehicle_speed: int
    switch: int
    equipment: int
    monitor_disable: int


COMMON = Inputs(0x0A6A, 0x0A6D, 0x0A5E, 0x0A9A, 0x0A46, 0x0055, 0x009C)
AA = Inputs(0x0A6E, 0x0A71, 0x0A63, 0x0A9E, 0x0A4A, 0x0056, 0x009D)


class SchedulerProbe(CallerProbe):
    def __init__(self, image, layout, scheduler):
        super().__init__(image, layout)
        self.scheduler = scheduler
        self.selected = []

    def step(self, pc):
        if self.scheduler <= pc < self.scheduler + 0x42:
            ins = decode(self.mem, pc)
            if ins.mn == "JSR":
                self.selected.append(ins.target())
                self.jump(pc + ins.size)
                return
        super().step(pc)


def check_scheduler(image, layout, scheduler, entries):
    cpu = SchedulerProbe(image, layout, scheduler)
    selected_by_monitor = [[] for _ in entries]
    for phase in range(256):
        cpu.ram_byte(MAIN_COUNTER, (phase - 1) & 0xFF)
        cpu.call(0x0C000, max_steps=200)
        assert cpu.ram_byte(MAIN_COUNTER) == phase
        cpu.selected.clear()
        cpu.call(scheduler, max_steps=36)
        assert cpu.sp == 0x8FFE
        for entry, phases in zip(entries, selected_by_monitor):
            if entry in cpu.selected:
                assert cpu.selected.count(entry) == 1
                phases.append(phase)
    for phases, interval in zip(selected_by_monitor, (1, 8, 16, 128)):
        assert phases == list(range(interval - 1, 256, interval)), phases
    return 256


class Monitor:
    def __init__(self, image, layout, entry, fault, inputs, armed=True):
        self.image, self.layout = image, layout
        self.entry, self.fault, self.inputs = entry, fault, inputs
        self.armed = armed
        self.calls = self.resets = 0

    def probe(self, snapshot=None):
        return CallerProbe(self.image, self.layout, snapshot)

    def call(self, cpu, qualifies=False, reports=False):
        check_call(cpu, self.layout, self.entry, self.fault, qualifies, reports)
        assert bit(cpu, CURRENT + self.fault.bitmap, self.fault.bitmap_mask) == reports
        self.calls += 1

    def reset(self, cpu, retained):
        self.resets += 1
        return self.probe(boot(self.image, self.layout, ram(cpu), retained))

    def flags(self, cpu, prior, result):
        assert bit(cpu, self.fault.prior, self.fault.prior_mask) == prior
        assert bit(cpu, self.fault.result, self.fault.result_mask) == result

    def calibration(self, offsets):
        return tuple(read_calibration(self.image, self.entry + off, op)[1] for off, op in offsets)


def lifecycle(monitor, seed_failure, check_pass):
    first = monitor.probe()
    seed_failure(first)
    monitor.call(first, qualifies=monitor.armed)
    monitor.flags(first, monitor.armed, monitor.armed)
    monitor.call(first)
    monitor.flags(first, monitor.armed, monitor.armed)
    if not monitor.armed:
        return

    warm = monitor.reset(first, retained=True)
    monitor.flags(warm, prior=True, result=False)
    passed = monitor.probe(ram(warm))
    check_pass(passed)
    monitor.flags(passed, prior=False, result=False)
    seed_failure(warm)
    monitor.call(warm, qualifies=True, reports=True)
    monitor.flags(warm, prior=True, result=True)

    cold = monitor.reset(first, retained=False)
    monitor.flags(cold, prior=False, result=False)
    seed_failure(cold)
    monitor.call(cold, qualifies=True)
    monitor.flags(cold, prior=True, result=True)


def check_p1281(monitor):
    inputs = monitor.inputs
    start_min, start_max, battery_min, done, speed_count = monitor.calibration(
        ((0x04, "CMPA"), (0x0C, "CMPA"), (0x18, "CMPA"), (0x40, "CMPA"), (0x68, "CMPA"))
    )
    assert (start_min, start_max, battery_min, done, speed_count) == (0x79, 0xE4, 0x68, 0xC7, 0xFF)

    def seed(cpu):
        cpu.ram_byte(inputs.start_coolant, start_min)
        cpu.ram_byte(inputs.start_battery, battery_min)
        cpu.ram_byte(inputs.coolant, done - 1)
        cpu.ram_byte(ENGINE_RUNNING, 0x80)
        cpu.ram_byte(START_FLAGS, 0)
        cpu.ram_byte(inputs.monitor_disable, 0)
        cpu.ram_byte(0x06B4, 0)  # SensorFaultFlags
        cpu.ram_byte(0x0509, 0)  # FaultSet09
        cpu.ram_byte(inputs.vehicle_speed, 0x38)
        cpu.ram_word(COUNT_3S, 0xFF00)
        cpu.ram_byte(SPEED_COUNT, speed_count)

    def good(cpu):
        seed(cpu)
        cpu.ram_byte(inputs.coolant, done)
        monitor.call(cpu, qualifies=True)
        assert bit(cpu, START_FLAGS, 4)

    for offset, value, reaches, done_flag in (
        (inputs.start_coolant, start_min - 1, False, True),
        (inputs.start_coolant, start_max - 1, True, True),
        (inputs.start_coolant, start_max, False, True),
        (inputs.start_battery, battery_min - 1, False, True),
        (inputs.vehicle_speed, 0x37, False, False),
        (COUNT_3S, 0xFE, False, False),
        (inputs.monitor_disable, 8, False, False),
        (ENGINE_RUNNING, 0, False, False),
    ):
        cpu = monitor.probe()
        seed(cpu)
        cpu.ram_byte(offset, value)
        monitor.call(cpu, qualifies=reaches)
        assert bit(cpu, START_FLAGS, 4) == done_flag
        monitor.flags(cpu, reaches, reaches)

    cpu = monitor.probe()
    seed(cpu)
    cpu.ram_byte(SPEED_COUNT, speed_count - 1)
    cpu.ram_byte(MAIN_COUNTER, 1)
    monitor.call(cpu)
    assert cpu.ram_byte(SPEED_COUNT) == speed_count - 1
    cpu.ram_byte(MAIN_COUNTER, 0)
    monitor.call(cpu)
    assert cpu.ram_byte(SPEED_COUNT) == speed_count
    monitor.call(cpu, qualifies=True)
    monitor.flags(cpu, prior=True, result=True)
    lifecycle(monitor, seed, good)


def check_p0125(monitor):
    inputs = monitor.inputs
    (done,) = monitor.calibration(((0x24, "CMPA"),))
    table = decode(monitor.image, monitor.entry + 0x2E)
    assert table.mn == "LDX" and table.mode == "IMM16"
    address = dict(table.vals)["jjkk"]
    assert monitor.image[address:address + 6] == (
        bytes.fromhex("06 80 58 FF 63 BD") if monitor.armed else bytes.fromhex("04 80 58 FF 63 70")
    )
    assert done == (0x7D if monitor.armed else 0x8A)
    limit = monitor.image[address + 5]

    def seed(cpu):
        cpu.ram_byte(inputs.coolant, done - 1)
        cpu.ram_byte(inputs.start_coolant, 0x63)
        cpu.ram_byte(ENGINE_RUNNING, 0x80)
        cpu.ram_byte(CAM_CRANK_FLAGS, 0)
        cpu.ram_byte(inputs.monitor_disable, 0)
        cpu.ram_byte(0x0502, 0)  # FaultSet02
        cpu.ram_byte(COUNT_3S, limit + 1)

    def good(cpu):
        seed(cpu)
        cpu.ram_byte(inputs.coolant, done)
        monitor.call(cpu, qualifies=True)
        assert bit(cpu, CAM_CRANK_FLAGS, 0x40)

    for count in (limit - 1, limit, limit + 1):
        cpu = monitor.probe()
        seed(cpu)
        cpu.ram_byte(COUNT_3S, count)
        failure = monitor.armed and count > limit
        monitor.call(cpu, qualifies=failure)
        monitor.flags(cpu, failure, failure)
        assert bit(cpu, CAM_CRANK_FLAGS, 0x40) == (failure or not monitor.armed)

    lifecycle(monitor, seed, good)


def check_idle(monitor):
    inputs = monitor.inputs
    high, low, delay, drop_limit, drop_count, stability = monitor.calibration(
        ((0x22, "CPE"), (0x2E, "CPE"), (0x50, "CMPA"), (0x6A, "CPE"),
         (0x7C, "CMPA"), (0x138, "CMPA"))
    )
    assert (high, low, delay, drop_count, stability) == (0x0640, 0x0320, 0xC8, 2, 0x13)
    assert drop_limit == (0x01E0 if monitor.armed else 0x0200)
    target = 0x2000

    def seed(cpu):
        cpu.ram_word(IDLE_TARGET, target)
        cpu.ram_word(RPM, target + high + 1)
        cpu.ram_word(IDLE_RPM_REFERENCE, 0)
        cpu.ram_byte(IDLE_TIMER, delay - 1)
        cpu.ram_byte(IDLE_DROP_COUNT, drop_count - 1)
        cpu.ram_byte(ENGINE_RUNNING, 0x80)
        cpu.ram_byte(0x0D00, 0x20)  # SparkFlags
        cpu.ram_byte(0x0C30, 0)  # ThrottleState
        cpu.ram_byte(inputs.switch, 1)
        cpu.ram_byte(inputs.switch + 1, 0)
        cpu.ram_byte(inputs.monitor_disable, 0)
        cpu.ram_byte(0x00AA if inputs is AA else 0x00A9, 0)  # MonStatusPurge
        cpu.ram_word(inputs.vehicle_speed - 2, 0)
        cpu.ram_byte(0x0502, 0)
        cpu.ram_byte(0x0505, 0)
        cpu.ram_byte(0x06B4, 0)
        cpu.ram_byte(0x092E, 0)  # DiagCommand
        cpu.ram_byte(0x0801, 0x0C if monitor.image[0x032E] & 0x40 else 0x0D)
        cpu.ram_byte(0x000C, 0xE3)  # Baro
        cpu.ram_byte(0x0A89 if inputs is AA else 0x0A85, 8)  # ManifoldVacuum
        cpu.ram_byte(COUNT_3S, stability)
        cpu.ram_byte(START_DELAY, 0)
        cpu.ram_byte(IDLE_FLAGS, 0)

    def good(cpu):
        seed(cpu)
        cpu.ram_word(RPM, target)
        monitor.call(cpu)
        assert bit(cpu, IDLE_FLAGS, 0x80)
        cpu.ram_byte(START_DELAY, 1)
        monitor.call(cpu, qualifies=True)

    for error, fails in ((-low - 1, True), (-low, False), (0, False), (high, False), (high + 1, True)):
        cpu = monitor.probe()
        seed(cpu)
        cpu.ram_word(RPM, target + error)
        failure = monitor.armed and fails
        monitor.call(cpu, qualifies=failure)
        monitor.flags(cpu, failure, failure)
        assert bit(cpu, IDLE_FLAGS, 0x80) == (monitor.armed and not fails)

    for starting_timer in (delay - 2, delay - 1):
        cpu = monitor.probe()
        seed(cpu)
        cpu.ram_byte(IDLE_TIMER, starting_timer)
        monitor.call(cpu, qualifies=monitor.armed and starting_timer == delay - 1)

    for starting_count in (drop_count - 2, drop_count - 1):
        cpu = monitor.probe()
        seed(cpu)
        cpu.ram_byte(IDLE_DROP_COUNT, starting_count)
        monitor.call(cpu, qualifies=monitor.armed and starting_count == drop_count - 1)

    for drop in (drop_limit - 1, drop_limit, drop_limit + 1):
        cpu = monitor.probe()
        seed(cpu)
        cpu.ram_word(IDLE_RPM_REFERENCE, cpu.ram_word(RPM) + drop)
        monitor.call(cpu, qualifies=monitor.armed and drop < drop_limit)
        assert bit(cpu, IDLE_FLAGS, 0x80) == (monitor.armed and drop >= drop_limit)

    lifecycle(monitor, seed, good)


def check_psp(monitor):
    inputs = monitor.inputs
    count, speed, rpm_high = monitor.calibration(((0x46, "CMPB"), (0x6C, "CMPA"), (0x76, "CMPA")))
    assert (count, speed, rpm_high) == (
        (0xC7, 0x64, 0xFF) if monitor.armed else (0x95, 0x50, 0xFF)
    )

    def seed(cpu):
        cpu.ram_byte(inputs.equipment, 4)
        cpu.ram_byte(inputs.switch + 1, 0x40)
        cpu.ram_byte(inputs.vehicle_speed, speed + 1)
        cpu.ram_word(RPM, (rpm_high - 1) << 8)
        cpu.ram_byte(ENGINE_RUNNING, 0x80)
        cpu.ram_byte(inputs.monitor_disable, 0)
        cpu.ram_byte(START_DELAY, 0)
        cpu.ram_byte(CAM_CRANK_FLAGS, 0)
        cpu.ram_byte(PSP_ON_COUNT, count - 1)
        cpu.ram_byte(PSP_OFF_COUNT, 0)

    def good(cpu):
        seed(cpu)
        cpu.ram_byte(inputs.switch + 1, 0)
        cpu.ram_byte(PSP_OFF_COUNT, count - 2)
        monitor.call(cpu)
        assert cpu.ram_byte(PSP_OFF_COUNT) == count - 1
        monitor.flags(cpu, prior=True, result=False)
        monitor.call(cpu, qualifies=True)
        assert bit(cpu, CAM_CRANK_FLAGS, 8)

    for offset, value, fails in (
        (inputs.vehicle_speed, speed - 1, False),
        (inputs.vehicle_speed, speed, False),
        (inputs.vehicle_speed, speed + 1, True),
        (RPM, rpm_high - 1, True),
        (RPM, rpm_high, False),
        (PSP_ON_COUNT, count - 2, False),
        (PSP_ON_COUNT, count - 1, True),
        (inputs.equipment, 0, False),
    ):
        cpu = monitor.probe()
        seed(cpu)
        cpu.ram_byte(offset, value)
        failure = monitor.armed and fails
        monitor.call(cpu, qualifies=failure)
        monitor.flags(cpu, failure, failure)
        assert bit(cpu, CAM_CRANK_FLAGS, 8) == failure

    lifecycle(monitor, seed, good)


def main():
    for pn, layout, image in stock_images():
        inputs = AA if pn == "05032017AA" else COMMON
        equipment = CallerProbe(image, layout)
        equipment.call(TCC_ENTRIES[pn][2], max_steps=500)  # EquipmentInit
        assert equipment.sp == 0x8FFE
        assert image[0x0331] & 8 and bit(equipment, inputs.equipment, 4)

        scheduler = layout.vss_phase - 0x2E
        specifications = (
            (0x00, "P1281", 0x83, 0, check_p1281),
            (0x20, "P1294", 0x03 if inputs is AA else 0xC3, 0x80, check_idle),
            (0x2A, "P0551", 0x83 if inputs is AA else 0xC3, 0x08, check_psp),
            (0x3E, "P0125", 0x03 if inputs is AA else 0xC3, 0x10, check_p0125),
        )
        rows = {fault.pcode: fault for fault in fault_rows(image, layout)}
        entries, counts, resets = [], [], 0
        for offset, pcode, attrs, option, check in specifications:
            call = decode(image, scheduler + offset)
            assert call.mn == "JSR" and call.target() >> 16 == 2
            entry = call.target()
            entries.append(entry)
            fault = rows[pcode]
            armed = not option or bool(image[0x0340] & option)
            assert fault.attrs == attrs
            assert armed == (not option or inputs is COMMON)
            monitor = Monitor(image, layout, entry, fault, inputs, armed)
            check(monitor)
            resets += monitor.resets
            counts.append(f"{pcode} {monitor.calls}")

        phases = check_scheduler(image, layout, scheduler, entries)
        print(f"{pn}: {', '.join(counts)} calls, {resets} modeled resets, {phases} scheduler phases")


if __name__ == "__main__":
    main()

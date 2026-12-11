from pathlib import Path
import re

root = Path("support/sbec3/src")
roms = {
    "05007038": (1, False),
    "05293148AA": (1, False),
    "05269833AH": (2, False),
    "05269833AI": (2, True),
    "05293190AC": (2, True),
    "05032017AA": (2, True),
}

def source(rom, bank):
    return (root / rom / f"bank{bank}.asm").read_text(encoding="utf-8")

def block(asm, label):
    start = asm.index("\n" + label + ":")
    return asm[start + 1:].split("\n;----", 1)[0]

def opcodes(text):
    return "\n".join(
        " ".join(code.split())
        for line in text.splitlines()
        if (code := line.split(";", 1)[0].strip())
    )

def assert_order(code, *parts):
    end = 0
    for part in parts:
        end = code.index(part, end) + len(part)

for rom, (bank, clears) in roms.items():
    ring = opcodes(block(source(rom, 0), "RingFindLatest"))
    sri = opcodes(block(source(rom, bank), "SriMileageStore"))
    assert ("CLRW >Scratch8,Z" in ring) == clears, rom
    assert_order(ring, "BSET <Scratch8,Z,#$01", "ANDP #$FEFF",
                 "BRSET <Scratch8,Z,#$01", "ORP #$0100", "RTS")
    assert_order(sri, "BRSET >EepromFlags,Z,#$80", "BRCLR >VssFlags,Z,#$04",
                 "BRSET >FaultSet07,Z,#$01", "JSR RingFindLatest",
                 "JSR ReportFault", "BCLR >VssFlags,Z,#$04",
                 "BCLR >VssFlags,Z,#$04", "BSET >EepromFlags,Z,#$C0")
    assert not re.search(r"\b(?:ANDP|ORP|STAA >TMSK1|BCLR >TMSK1)\b", sri)
    print(f"{rom} local Scratch8 clear={clears}, SRI request gates/consume order verified")

left, right = list(roms)[:2]
for bank, label in [(0, "RingFindLatest"), (1, "SriMileageStore"), (0, "Isr_GPT_IC3"),
                    (0, "Isr_PIT"), (0, "PeriodChangeTrack"), (0, "MulShift"),
                    (1, "VssPulseCalc"), (1, "ObdRecordFlags"),
                    (1, "MonitorFlagsClear"), (1, "BusRpmHold")]:
    assert opcodes(block(source(left, bank), label)) == opcodes(block(source(right, bank), label)), label
    print(f"Family C normalized blocks match: {label}")

for rom in (left, right):
    bank0 = source(rom, 0)
    bank1 = source(rom, 1)
    assert re.search(r"Options0326:\s+dc\.b\s+\$40\b", bank0)
    assert_order(opcodes(block(bank0, "Isr_GPT_IC3")), "ORP #$00E0", "BRSET >PORTGP,Z,#$04",
                 "INCW >Vss052,Z", "BRSET >Options0326,#$20", "TSTW >Vss052,Z",
                 "BNE L0E5B2", "BRA L0E5AE", "L0E5AE:", "BSET >VssFlags,Z,#$04")
    assert_order(opcodes(block(bank0, "Isr_PIT")), "ORP #$0060", "JSR HighRpmTimerPit",
                 "JSR ObdRequest", "BRA L0E884", "JSR ChargeControl", "L0E884:", "RTI")
    assert_order(opcodes(block(bank1, "ObdRecordFlags")), "CLR <Scratch0,Z", "CMPB #$0D",
                 "BCC L1FB64", "INC <Scratch0,Z", "BRA L1FB20", "L1FB64:", "RTS")
    main = bank0.split("\nMainLoop:", 1)[1].split("\nL0746E:", 1)[0]
    assert_order(opcodes(main), "JSR IdleControl", "JSR CrankFuel", "JSR ObdMonitorMain",
                 "JSR BusRpmHold", "JSR SriMileageStore", "JSR NvUpdate")
    print(f"{rom} IC3 wrap, PIT phase, OBD scratch counter and Main order verified")

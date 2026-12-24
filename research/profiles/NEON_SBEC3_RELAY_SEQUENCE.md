# SBEC3 128 KiB — expected ASD and fuel pump relay sequence

Date: 2026-12-03, times updated 2026-12-24 for the 16.000 MHz system clock (31.25 kHz reference,
[fcc-crosscheck.md](../../docs/en/fcc-crosscheck.md#the-system-clock-is-16000-mhz-not-16777-mhz); until
then the model ran at 16.777 MHz and the times were about 4.6 % shorter). Status: research, derived from
the stock code and its CPU16 model; not measured on a PCM or on this bench. Applies to the bench status inputs ASD (GPIO23) and FUEL_PUMP (GPIO19), which
read LOW while the PCM low-side driver pulls the relay coil to ground (relay on). MIL (GPIO18) is not
covered here.

Sources: neon-sbec3-firmware commits fe106dae1eafc793ded491ba3c95de75fbb1794a (bit polarity, `AsdRelayControl`) and
f05e11b57d9bec52a9f010e54f74a326ee4ba527 and 660a3dcf503e256895ac3e7b86985d34910eb16c
(`tools/crank_cam_fixture.py --relays`, results recorded in `RELAY_EXPECTED`), stock ROMs 04887050 and 05293013AC, candidate pattern
[NEON_420A_CANDIDATE_01](https://github.com/DDex89/ECU-Test-Bench/blob/111bf8121038b48e3d70daafe0e1c80c2b580583/profiles/NEON_420A_CANDIDATE_01.md) (private bench repository) with the locking MCU polarity.

## How the stock code drives the relays

- The two relays are bits 4 (ASD) and 3 (fuel pump) of `ControlFlags943`, sent to the PCM output driver
  over QSPI. The driver bits are active low: a set bit is an output off (`CheckPowerDown` writes $FF
  to switch everything off, `Reset` writes $E7, which leaves only these two on).
- `AsdRelayControl` (main loop, about 12.5 ms per pass) switches both off once two conditions hold:
  no crank reference for `AsdOffRefCount*` (32.77 ms steps; stock 24 = 0.79 s, 16 = 0.52 s once the
  engine has turned about 13 s, 69 = 2.26 s cold with the battery below 11.0 V), and at least
  `AsdOffTimeWarm`/`AsdOffTimeCold` main-loop passes since reset, the first cam/crank sync or the
  engine start (stock 58 / 118 passes, coolant at or above / below 15 °C).
- At the first cam/crank sync `Isr_GPT_PAI` switches both on at once from the interrupt, without
  waiting for the main loop.
- These 128 KiB ROMs have no crank-only path: without a cam signal there is no sync, so the relays
  are not switched on by cranking.

## Expected sequence (model, both ROMs alike)

Times are from PCM power-on (reset vector); battery about 14 V, coolant 90 °C unless stated. The
battery threshold for the cold value is 11.0 V as the PCM reads it, which differs from the voltage at
the connector by the input stage.

| Case | ASD / FUEL_PUMP inputs |
|---|---|
| Key-on, no cranking | LOW (on) from Reset, HIGH (off) at 0.74 s |
| Key-on, coolant 0 °C | LOW from Reset, HIGH at 1.48 s |
| Cranking 200 rpm from 1.52 s, stopped at 6.32 s | LOW → HIGH at 0.74 s; LOW again at the first sync (1.56 s); HIGH 0.75 s after the last crank edge |
| The same without cam signal | HIGH from 0.74 s and stays HIGH while cranking |
| 800 rpm for 9 s, then stopped | LOW again 12 ms after the first crank edge; HIGH 0.79 s after the last edge |
| 1500 rpm for 32 s, then stopped | HIGH 0.53 s after the last edge (`AsdOffRefCountRunning`: the engine has turned more than about 13 s) |
| Cranking 200 rpm at 0 °C and 10.5 V, then stopped | LOW → HIGH at 1.48 s; LOW at the first sync (1.56 s); HIGH 2.23 s after the last edge (`AsdOffRefCountColdLowVolts`) |

05269854 (the owner's 1996 SOHC ECU, family A, the 04887050 program with three code changes;
ReCore `references/05269854`, SHA-256 aef58a61…) has the same five relay constants (58/118/16/24/69).
The model run on its FLASH (neon-sbec3-firmware 91ec743, with its unnamed analog inputs and relay
flag mapped to the 04887050 addresses after checking the code) matches 04887050 within 0.1 ms in all
seven cases, including the cold rows: the table above applies to this ECU as it stands. The first sync
of the 200 rpm crank comes about 42 ms after the first edge (1.56 s), warm and cold.

A bench run can use these as pass/fail windows once the bench inputs are verified on a powered PCM:
allow the main-loop pass (about 12.5 ms), the 2 ms sampling step of the model and the input filter of
the bench (10 nF, about 78 µs). An earlier model run put the warm first sync of 04887050 and 05269854
one cam window later (1.69 s). That came from two model errors, corrected in neon-sbec3-firmware
ad00ed9: the simulator read the operand of `CLR`/`CLRW`, and the fixture cleared a GPT flag on any
zero write. On the MCU `CLR` is write-only (CPU16 Reference Manual 8.2.2.2) and a flag clears only
when read as 1 and then written 0 (Motorola EB265).

## Open

- Measured PCM behaviour: board driver, relay coil load and the real reset-to-output delay are not
  modelled. `hardwareVerified` stays false.
- 256 KiB ROMs and family C also switch the relays on from `Isr_GPT_IC1` with a cam fault set; not
  covered here.
- Actuator tests, the diagnostic command $18 and a leak detection monitor phase (`LdpFlags3` bit 3)
  override this sequence.

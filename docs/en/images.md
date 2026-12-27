# SBEC3 flash images: survey

Russian version: [../ru/images.md](../ru/images.md).

First look at the images collected so far: what each file is, how the flash is laid out, the
checksum, and which images share code. Everything here can be reproduced with
`python3 tools/survey.py roms/*.bin`. Tags: **[code]** read from the images, **[source]** from a
named outside source, **[inferred]** a conclusion that still needs confirming.

## Images

See [emissions applications and ROM evidence](emissions-calibrations.md) for the FCA and Mopar sources and the per-ROM comparison.

| File | Flash | RAM (stack top) | Header | Reset entry | Family | Build stamp | Vehicle |
|---|---|---|---|---|---|---|---|
| `04887050` | 128 KB | 2 KB ($F87FE) | $03DDD | $0C760 | A | | 1996 FJ 2.0 DOHC automatic, FED/Taiwan/CAL [FCA] |
| `04887051` | 128 KB | 2 KB | $03DDD | $0C760 | A | | 1996 FJ 2.0 DOHC manual, FED/CAL [FCA] |
| `05269854` | 128 KB | 2 KB ($F87FE) | $03DDD | $0C760 | A | | 1996 PL 2.0 SOHC, 3-speed ATX FWD, BUX/ECE [owner-read configuration; research] |
| `05293013AC` | 128 KB | 2 KB | $03E08 | $0C860 | B | 960716 | 1997 Eagle Talon, manual [source: 2GNT forum] |
| `05293014AC` | 128 KB | 2 KB | $03E08 | $0C860 | B | 961211 | 1997 Mitsubishi Eclipse (VIN 4A3AK44Y0VE097567 in the SBECBootLoader README) [source] |
| `05007038` | 128 KB | 2 KB | $00302 | $06A00 | C | | Mopar Performance P5007038 match, 1997–99 Neon DOHC manual [catalog] |
| `05293148AA` | 128 KB | 2 KB | $00302 | $06A00 | C | | 1998–99 PL Neon 2.0 SOHC manual, FED [FCA] |
| `05269833AH` | 256 KB | 4 KB ($F8FFE) | $00302 | $0D132 | D | 970804 | 1998 FJ 2.0 manual, FED/CAL [FCA] |
| `05269833AI` | 256 KB | 4 KB | $00302 | $0D08C | E | | 1998 FJ 2.0 manual, FED/CAL [FCA] |
| `05269834AJ` | 256 KB | 4 KB | $00302 | $0D08C | E | | 1998 FJ 2.0 automatic, FED/CAL [FCA] |
| `05293190AC` | 256 KB | 4 KB | $00302 | $0D08C | F | 980929 | 1999 Mitsubishi Eclipse, manual [source: 2GNT forum and calibration page] |
| `05032017AA` | 256 KB | 4 KB | $00302 | $0D08C | G | | unknown; copyright 1998 |

- **Families.** Images with an identical exception vector table ($00000-$001FF) are put in one
  family; inside a family the vector tables, and so most likely the code, are the same. Families E,
  F and G share the reset entry and the padded block layout, so they are probably revisions of one
  program. How far the families differ will be measured once the disassembler exists (stage 2). [code]
- **Two generations of hardware.** 128 KB flash with 2 KB RAM (stack top $F87FE) and 256 KB flash
  with 4 KB RAM ($F8FFE). That matches the 68HC16Z2 (2 KB) and 68HC16Z3 (4 KB) named on the 2GNT
  forum. The build stamps of the 128 KB images are from 1996 and those of the 256 KB images from 1997
  and 1998. [code] [source]
- **Build stamp.** Four images contain a 12-digit string whose last six digits read as a date
  (960716 = 16 July 1996 and so on). [inferred]
- **Family C header.** 05007038 has $98 in the first revision-byte position; 05293148AA stores ASCII AA. These bytes identify the images in the archive. [code]

### Notes on the files received

- `05293013AC` and `05293063AC` arrived as 256 KB files that hold the same 128 KB image twice
  (read from a 128 KB chip as if it were 256 KB). Only the first half is used.
- The file named `05293063AC` carries part number **05293148AA** in its header, so it is listed
  under that number.
- The files named `05269834AI` and `05269834aj` are identical and their header says **AJ**.
- `05293190AC_99_eclipse` and `05293013AC_97_taloon` were duplicates of `05293190AC` and
  `05293013AC`.

## Memory layout (first look)

| Range | Content |
|---|---|
| $00000-$00007 | CPU16 reset vector: word 0 holds ZK, SK and PK ($0FF0: ZK = 0, SK = F, PK = 0), then the initial PC, SP and IZ. The PC is the reset entry above; SP is $87FE or $8FFE in bank F, so RAM sits at $F8000 [code] |
| $00008-$001FF | Exception vectors, 16-bit addresses in bank 0. About 27 distinct targets; all unused vectors point to the reset entry [code] |
| $00200-$00203 | $0000 and the address of the header block [code] |
| $00204-$002FF | $FF filler (in families B, D and F only up to $00283 or $0028F, followed by data) [code] |
| Header block | Part number (4 bytes BCD), revision (2 ASCII letters), one byte ($A0 or $B0), six spaces, checksum correction byte (+13), then further bytes. Family A uses a different form: part number, $0A, part number again, $0A, one byte [code] |
| Calibration | Families A and B: header at the **end** of the calibration ($03DDD / $03E08), $FF up to $03FFF, code from about $04000. Families C-G: header at the **start**, $00302. In the 256 KB images the data ends around $04A1A-$04AE4 ($05839 in 05032017AA), followed by $FF up to $06FFF [code] |
| Code | 256 KB images: modules padded to 2 KB or 4 KB boundaries up to $3FFDB. Family C is packed without padding [code] |
| End | "COPYRIGHT 199x CHRYSLER CORPORATION" just before the end ($1FFDC or $3FFDC). Family C has no copyright string [code] |

Peripheral registers: the SBECBootLoader kernels reach the serial interface as `$7C0C,Z` with Z
set to $F8000, that is $FFC0C, the SCI status register of the 68HC16Z queued serial module
(registers at $FFxxx). [source: SBECBootLoader]

In bootstrap mode (voltage on SCI RX at power-on) RAM is mapped at $00000 and an 8 KB mask ROM
appears at $E0000; the flash is then reached at $40000 by the reflash kernels. [source: 2GNT forum,
SBECBootLoader]

## Checksum

The 8-bit sum of every byte of the image equals the last byte of the part number (header + 3);
header + 13 is the correction byte that is adjusted to make it so. This is the scheme of
`checksum.py` in SBECBootLoader, and it holds for all eleven images. It is the same idea as in the
1995 FCC firmware, where the sum must equal the last byte of the part number at $B805. [code]

In the code the check is `ChecksumCheck` ($2191E), called from `CheckPowerDown` (the power-down path)
once input bit $1000.3 has read set 32 times in a row, not at start-up. `SumBanks` ($2195E) adds the bytes of two banks at a time
(0 and 1, then 2 and 3) in 16 KB steps; the result is compared with `ChecksumTarget` ($0305 in
05293190AC) and a mismatch reports P0601. It is a plain 8-bit sum, not a CRC. TunerPro does not
correct it; run `tools/fixsum.py --fix` on an edited image. [code]

In family A, header + 13 is $FF; the byte after the repeated part number ($D3 / $06) is probably the
correction byte there. [inferred]

## Next steps

Stage 2 is done, see [tools.md](tools.md): disassembler, assembler and source generator, with all
eleven images rebuilt byte for byte. It also confirmed that Z points at RAM ($F8000) and that
extended addresses read the calibration in bank 0. The reference image is **05293190AC**, because
outside reference addresses exist for it. The 1996 PL SOHC controller is now identified as 05269854 (family A); its [independent stock build and limited XDF](../catalogue/05269854.md) have been checked locally.

## 05269854 — research intake (2026-12-04)

- Evidence: original 131,072-byte FLASH, 512-byte EEPROM and SCI configuration report read from an installed ECU. SCI reports SBEC3, model year 1996, Chrysler PL, 2.0 L I4 E-W SOHC, naturally aspirated, SFI, unleaded, ATX 3-speed FWD, BUX/ECE, single-speed single fan. The software family field is 16; this is not the repository's family identifier.
- FLASH SHA-256: `aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38`. Header $03DDD contains BCD 05 26 98 54, repeated after $0A. Whole-image 8-bit sum $54 matches header + 3. Reset words: $0FF0 $C760 $87FE $8000. Vector-table SHA-256 (first $200 bytes): `72e85e8bbfd5efdcf522d4cda82190134f6ab3265f33a570ef002735068209a6`, matching rebuilt 04887050. Family A classification follows the repository's vector-table definition; complete code equivalence is NOT established.
- The PT/WOT fuel tables ($07C2/$0715) and PT/WOT spark tables ($1544/$1497) have 17 RPM columns, 608–6496 rpm; PT 17 rows, WOT 9 rows. The calibration is not interchangeable with the DOHC reference. The raw limiter bytes $10F8–$10FB are BD D2 AC BC; the exact-ROM cut and resume rules were verified in the CPU16 simulator. BARO tables differ: $033B has four points (31,0; 63,5; 94,8; 156,12), $06F1 has three (178,31; 202,16; 227,0), raw units.
- Static intake: the independent source builds byte-identically, changed offsets against both family A references are classified, and the limited XDF covers six tables and four limiter bytes and passed structural checks with one coverage warning. [Evidence and remaining checks](../catalogue/05269854.md).

- Follow-up research: [option and ADC/CCD evidence](../en/05269854-adc-ccd.md), with the [complete 854 research index](../catalogue/05269854.md). The 854 definition remains limited and native full-system qualification is open.

- OPTIONS-XDF-10: expanded research XDF to 37 entries (27 flags). Earlier exact-ROM structural check applies only to the original ten items; expanded validation pending.

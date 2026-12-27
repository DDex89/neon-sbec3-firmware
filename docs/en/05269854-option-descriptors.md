# 05269854 option descriptor and CCD dispatch follow-up

Russian version: [../ru/05269854-option-descriptors.md](../ru/05269854-option-descriptors.md).

Evidence ID: SBEC3-stock/05269854/OPTIONS-DESCRIPTORS-05. Pinned source 8cdc32cf283e87d6661799f7d853ed5dcc9d9d1e. Static source extraction, not a native regression. Data runs are anchored backwards from the immediately following named routine address; only contiguous dc.b data are decoded. Five option tables contain 18 records / 424 bytes, plus four fan records / 64 bytes. No claim of physical output or complete predecessor reachability.

## ClosedLoopManager

[Source data](https://github.com/DDex89/neon-sbec3-firmware/blob/8cdc32cf283e87d6661799f7d853ed5dcc9d9d1e/src/05269854/bank0.asm#L10002-L10021). Record stride 14 bytes. Option mask offset(s) $0D.

| Address | Mask(s) | Raw bytes |
|---|---|---|
| $086DC | 80 | 05 01 05 A7 00 08 3D 28 3D 29 00 20 00 80 |
| $086EA | 40 | 05 22 05 AE 00 04 3D 28 3D 29 00 10 00 40 |
| $086F8 | 20 | 05 0B 05 13 00 02 12 C6 12 C7 00 08 00 20 |
| $08706 | 10 | 05 2C 05 34 00 01 12 C6 12 C7 00 04 00 10 |

## O2HeaterTest

[Source data](https://github.com/DDex89/neon-sbec3-firmware/blob/8cdc32cf283e87d6661799f7d853ed5dcc9d9d1e/src/05269854/bank1.asm#L10611-L10619). Record stride 33 bytes. Option mask offset(s) $1B.

| Address | Mask(s) | Raw bytes |
|---|---|---|
| $17456 | 80 | 02 DD 02 E1 02 D9 02 E5 02 D5 00 9F 01 F2 01 45 25 6F 25 73 25 7F 25 7B 25 77 80 80 08 08 80 08 08 |
| $17477 | 40 | 02 DE 02 E2 02 DA 02 E6 02 D6 00 A0 01 F4 01 45 25 70 25 74 25 80 25 7C 25 78 40 40 04 04 40 04 10 |
| $17498 | 20 | 02 DF 02 E3 02 DB 02 E7 02 D7 00 A1 01 F6 01 4A 25 71 25 75 25 81 25 7D 25 79 20 20 02 02 20 02 20 |
| $174B9 | 10 | 02 E0 02 E4 02 DC 02 E8 02 D8 00 A2 01 F0 01 4A 25 72 25 76 25 82 25 7E 25 7A 10 10 01 01 10 01 40 |

## O2MonitorB/O2IdleMonitor

[Source data](https://github.com/DDex89/neon-sbec3-firmware/blob/8cdc32cf283e87d6661799f7d853ed5dcc9d9d1e/src/05269854/bank1.asm#L11598-L11604). Record stride 54 bytes. Option mask offset(s) $30, $31.

| Address | Mask(s) | Raw bytes |
|---|---|---|
| $17F2C | 80/80 | 00 AD 05 1D 05 00 05 61 05 11 02 C0 02 AE 00 EA 00 EC 02 B9 02 BB 02 CA 02 CE 06 CA 02 C4 05 08 02 C2 25 25 25 27 25 28 25 2B 25 4F 25 51 02 80 80 80 80 20 80 08 |
| $17F62 | 40/40 | 00 AE 05 3E 05 21 05 62 05 32 02 C1 02 AF 00 EB 00 ED 02 BA 02 BC 02 CC 02 D0 06 CB 02 C5 05 29 02 C3 25 26 25 29 25 2A 25 2C 25 53 25 55 01 40 40 40 40 10 40 04 |

## O2ActivityWarm

[Source data](https://github.com/DDex89/neon-sbec3-firmware/blob/8cdc32cf283e87d6661799f7d853ed5dcc9d9d1e/src/05269854/bank1.asm#L15848-L15851). Record stride 16 bytes. Option mask offset(s) $01.

| Address | Mask(s) | Raw bytes |
|---|---|---|
| $1ACE2 | 80 | 00 80 01 38 00 01 05 01 01 5E 00 08 00 01 36 45 |
| $1ACF2 | 40 | 00 40 01 3C 00 02 05 22 01 5F 00 04 00 02 37 8F |
| $1AD02 | 20 | 00 20 01 44 00 02 05 0B 02 B1 00 00 00 04 3A 0F |
| $1AD12 | 10 | 00 10 01 44 00 04 05 2C 02 B2 00 00 00 08 3A 19 |

## O2NoActivityCold

[Source data](https://github.com/DDex89/neon-sbec3-firmware/blob/8cdc32cf283e87d6661799f7d853ed5dcc9d9d1e/src/05269854/bank1.asm#L16646-L16649). Record stride 16 bytes. Option mask offset(s) $03.

| Address | Mask(s) | Raw bytes |
|---|---|---|
| $1B5D6 | 80 | 05 01 00 80 3B 13 01 45 00 08 00 80 00 08 01 BE |
| $1B5E6 | 40 | 05 22 00 40 3C 17 01 4A 00 20 00 40 00 04 01 BF |
| $1B5F6 | 20 | 05 0B 00 20 3B 1D 01 45 00 10 00 20 00 02 01 C0 |
| $1B606 | 10 | 05 2C 00 10 3C 21 01 4A 00 40 00 10 00 01 01 C1 |

## FanRelayControl

[Source data](https://github.com/DDex89/neon-sbec3-firmware/blob/8cdc32cf283e87d6661799f7d853ed5dcc9d9d1e/src/05269854/bank1.asm#L9115-L9122). Record stride 16 bytes. 

| Address | Mask(s) | Raw bytes |
|---|---|---|
| $162CA | — | 04 38 FF FF 04 28 FF EF 00 00 FB C7 00 10 FB D7 |
| $162DA | — | 00 38 FF FF 00 28 FF EF 00 00 FF C7 00 10 FF D7 |
| $162EA | — | 00 18 FF FF 00 08 FF EF 00 00 FF E7 00 10 FF F7 |
| $162FA | — | 00 10 FF FF 00 00 FF EF 00 00 FF EF 00 00 FF EF |

## Option-gate conclusions

Four-row tables use 80/40/20/10 in that order; 031E=A2 admits 80 and 20, rejects 40 and 10. ClosedLoopManager uses dynamic AND from row+0D; O2HeaterTest uses row+1B; O2ActivityWarm row+01; both cold activity loops use row+03. O2MonitorB uses 17F2C, O2IdleMonitor uses 17F62; their common routine checks 0329 against row+31 then 031E against row+30. Stock 0329=97 and 031E=A2 both admit 80 and reject 40. These predicates resolve all seven additional dynamic-mask source sites from OPTIONS-READERS-04, not all indirect ROM consumers. The enabled configuration does not prove a monitor completes.

## CCD scheduled handler

Bank1 lines 6409–6424 contain 256 bytes immediately before JumpTable_145B6. Anchor 144B6 from 145B6 minus 256. There are 128 big-endian words. Handler 4B7A occurs at zero-based indices 7,23,39,55,71,87,103,119 (8 slots); dispatch entry 145C6 (index 4, byte offset 10 hex) jumps to L14B7A. On 854 option 031D.0 set, handler returns D=[RAM 0328,00], publishes message ID 1C to RAM 0425. The common publication at L14AEA stores ID, high/low payload and modulo-256 additive sum in one of 843A/8440/8446 queue records, conditional on free slot and bus gates. For payload p the logical four bytes are 1C,p,00,(1C+p)&FF. DOHC 031D=02 bypasses frame publication by returning ID zero. This is a conditional source trace; actual slot cadence, bus arbitration, RAM0328 producer and external meaning of ID 1C remain open. Not FCC dispatch evidence.

No ASM, ROM, calibration, XDF or CI changes. Next resolve payload producer and reviewed XDF metadata; native full paths remain open.

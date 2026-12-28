# Routine notes for 05293013AC (family B)

Read from the code of 05293013AC; also valid for 05293014AC (same code). Routines not listed here carry
their name over from 05293190AC (tools/port.py).

# SCI diagnostic command handlers of BusDataRequest (named 2026-12-29 by command number)

## 15F34 DiagCmd10
Handler of SCI diagnostic command $10, entry $00 of the BusDataRequest jump table at $158C0 (offset
(command - $10) x 4; commands $10-$2D).

## 15F72 DiagCmd11
Handler of SCI diagnostic command $11, entry $01 of the BusDataRequest jump table at $158C0 (offset
(command - $10) x 4; commands $10-$2D).

## 15F8C DiagCmd12
Handler of SCI diagnostic command $12, entry $02 of the BusDataRequest jump table at $158C0 (offset
(command - $10) x 4; commands $10-$2D).

## 15FA4 DiagCmd13
Handler of SCI diagnostic command $13, entry $03 of the BusDataRequest jump table at $158C0 (offset
(command - $10) x 4; commands $10-$2D).

## 16012 DiagCmd14
Handler of SCI diagnostic command $14, entry $04 of the BusDataRequest jump table at $158C0 (offset
(command - $10) x 4; commands $10-$2D).

## 16192 DiagCmd2A
Handler of SCI diagnostic command $2A, entry $1A of the BusDataRequest jump table at $158C0 (offset
(command - $10) x 4; commands $10-$2D).

## 161CE DiagCmd17
Handler of SCI diagnostic command $17, entry $07 of the BusDataRequest jump table at $158C0 (offset
(command - $10) x 4; commands $10-$2D).

## 161EC DiagCmdNone
Shared handler of the SCI commands without a function here ($15, $16, $18, $19, $1C, $1D, $1E, $24,
$2B, $2C, $2D): RTS. BusDataRequest jumps through its table at $158C0 (offset (command - $10) x 4;
commands $10-$2D).

## 161EE DiagCmd1A
Handler of SCI diagnostic command $1A, entry $0A of the BusDataRequest jump table at $158C0 (offset
(command - $10) x 4; commands $10-$2D).

## 16256 DiagCmd1B
Handler of SCI diagnostic command $1B, entry $0B of the BusDataRequest jump table at $158C0 (offset
(command - $10) x 4; commands $10-$2D).

## 16316 DiagCmd21
Handler of SCI diagnostic command $21, entry $11 of the BusDataRequest jump table at $158C0 (offset
(command - $10) x 4; commands $10-$2D).

## 1637C DiagCmd22
Handler of SCI diagnostic command $22, entry $12 of the BusDataRequest jump table at $158C0 (offset
(command - $10) x 4; commands $10-$2D).

## 163F0 DiagCmd23
Handler of SCI diagnostic command $23, entry $13 of the BusDataRequest jump table at $158C0 (offset
(command - $10) x 4; commands $10-$2D).

## 164D0 DiagCmd25
Handler of SCI diagnostic command $25, entry $15 of the BusDataRequest jump table at $158C0 (offset
(command - $10) x 4; commands $10-$2D).

## 16600 DiagCmd26
Handler of SCI diagnostic command $26, entry $16 of the BusDataRequest jump table at $158C0 (offset
(command - $10) x 4; commands $10-$2D).

## 16622 DiagCmd27
Handler of SCI diagnostic command $27, entry $17 of the BusDataRequest jump table at $158C0 (offset
(command - $10) x 4; commands $10-$2D).

## 16664 DiagCmd28
Handler of SCI diagnostic command $28, entry $18 of the BusDataRequest jump table at $158C0 (offset
(command - $10) x 4; commands $10-$2D).

## 1668C DiagCmd29
Handler of SCI diagnostic command $29, entry $19 of the BusDataRequest jump table at $158C0 (offset
(command - $10) x 4; commands $10-$2D).

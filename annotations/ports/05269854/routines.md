# Routine notes for 05269854 (family A program)

Read from the code of 05269854 (the family A program of 04887050).

# SCI diagnostic command handlers of BusDataRequest (named 2026-12-29 by command number)

## 12D60 DiagCmd10
Handler of SCI diagnostic command $10, entry $00 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 12D9E DiagCmd11
Handler of SCI diagnostic command $11, entry $01 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 12DB8 DiagCmd12
Handler of SCI diagnostic command $12, entry $02 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 12DD0 DiagCmd13
Handler of SCI diagnostic command $13, entry $03 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 12E3E DiagCmd14
Handler of SCI diagnostic command $14, entry $04 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 12F6E DiagCmd2A
Handler of SCI diagnostic command $2A, entry $1A of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 12FBA DiagCmd17
Handler of SCI diagnostic command $17, entry $07 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 12FD8 DiagCmdNone
Shared handler of the SCI commands without a function here ($15, $16, $18, $19, $1C, $1D, $1E, $24,
$2B, $2C, $2D): RTS. BusDataRequest jumps through its table at $12700 (offset (command - $10) x 4;
commands $10-$2D).

## 12FDA DiagCmd1A
Handler of SCI diagnostic command $1A, entry $0A of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 13036 DiagCmd1B
Handler of SCI diagnostic command $1B, entry $0B of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 130F6 DiagCmd21
Handler of SCI diagnostic command $21, entry $11 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 1315C DiagCmd22
Handler of SCI diagnostic command $22, entry $12 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 131D0 DiagCmd23
Handler of SCI diagnostic command $23, entry $13 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 132B0 DiagCmd25
Handler of SCI diagnostic command $25, entry $15 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 133E0 DiagCmd26
Handler of SCI diagnostic command $26, entry $16 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 13402 DiagCmd27
Handler of SCI diagnostic command $27, entry $17 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 13444 DiagCmd28
Handler of SCI diagnostic command $28, entry $18 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 1346C DiagCmd29
Handler of SCI diagnostic command $29, entry $19 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

# B04 • 05032017AA • QSPI

Base 893f21963665bb560712eb03f3f73de6676c66d7 on ecu/04-sbec3-stock-b03-b04. Use 04_B04_MULTI_MAIN_QSPI_20261221.zip from the same evidence directory as pack, extract pack/g05.zip into sibling g05. From edge run python verify_edge.py or bash replay.sh on Linux with Python 3 and assertions. Each boot forks 24 scenarios at offset -20. Only the first asynchronous completion is delayed. All later completions use +32.

Reference zero is the drop_all write at PC 0x382DE, step 159601 warm or 161638 cold. Offsets are logical instructions. At -20 through -11 IRQ admission is immediate and the recovery write moves to +122. At -10 through +2 and at +16 admission is at +90 and the write stays at zero. Recovery executes in both cases. Each 12-pass trace has 21 starts and 21 returns. Final busy, PCI and hardware error bytes are zero. Shared prefixes must not be counted as independent boot coverage. This does not validate physical timing, transfer contents or HIL.

Next check earlier completion before the busy test to locate where recovery is skipped.

# CAL-DISCOVERY-51 — scoped startup callee write and range review

2026-12-05. Read-only continuation of CAL50. Fetched pinned source revision 6a128c3eb135f90bfbaf6e77cb61612e8c0db0f5: bank0 a29905d26d99f79d36cf41ae991b0f764dea5b11, bank1 d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26, equates e510d3e87bda0bd149d810dd883fd147888086f1. No new ROM fetch, native execution, or physical test.

## Scoped startup call census

Re-extracted the 27 explicit calls in the CAL50 startup interval. All 12 distinct named targets have exactly one source definition across the two banks. Inspected the 12 routine sections delimited by source headers. All explicit direct subroutine calls inside those sections resolve to members of the same set. All recognized local branch targets are defined within their own reviewed section; no unresolved or escaping branch targets in that lexical scan. Each section ends in RTS. This establishes closure of the scanned explicit call/branch subset, not a complete executable control-flow graph or proof that all branches execute.

| Class | Count |
|---|---:|
| Unique callee sections | 12 |
| Explicit write sites inside callees | 33 |
| Resolved fixed-Z writes | 30 |
| Fixed-Z candidate-array overlaps in ordinary Z context | 0 |
| Computed writes inside callees | 3 |
| Additional computed write in startup caller interval | 1 |
| Explicit stack-save instructions inside callees | 6 |

## Computed destination review

Independent JavaScript loop enumeration of the four scoped computed write sites: the QSPI command buffer copy covers 16 unique destination-offset bytes, no candidate-array overlap; the broad startup clear covers 1742 or 1526 unique bytes for the two previously reviewed starts, no overlap; two conditional seed-copy sites collectively cover the 16 candidate bytes. The latter are intended producers, not an unexpected alias. Their stock enable condition was found inactive in CAL48–49, not independently reread from ROM this pass.

Results are offset-range arithmetic using source loop bounds and ordinary register context. No bus decode, live register-state, stack, interrupt, actual path or write transaction qualification. The four sites are a scoped subset of the 420-site global computed-write census; 416 are outside this pass, not a count of proven unsafe writes or a claim that none received earlier review. Six explicit callee stack-save sites and call/return stack activity still require dynamic qualification. No inference of memory availability or safe repurposing.

## Disposition

Scoped startup direct-call review and computed offset-range accounting complete for the stated source intervals. Full global indirect ownership, first-use correctness in the presence of interruptions, and physical retention remain OPEN. No changes to ASM, FLASH, calibration values, XDF, generators, CI or hardware. S01 OPEN.

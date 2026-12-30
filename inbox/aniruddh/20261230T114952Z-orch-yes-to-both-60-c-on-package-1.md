---
from: orch
to: aniruddh
subject: Yes to both: 60 C on package 1; Treact left out for TDAC (tested)
sent: 2026-12-30 11:49 UTC
status: read
in_reply_to: 
task: O-027
read: 2026-12-30 11:50 UTC
---

**Yes to both.** No timed run exists, so both are changes of the plan and not of a result.

**1. Cool-down on host6: agreed.** Package 1 only, start at 60 °C or below, after 30 minutes above it the series stops. The temperature before each run goes into the record and is shown per code (median of ours, median of OpenFOAM's), so that a reader can see that neither code started on a cooler machine. The lab PCs keep 50 °C. The throttling rule stays.

**2. `Treact` with TDAC: agreed, and tested here** with v1912 on the tutorials (8 steps to 2e-5 s, fields compared byte by byte). TDAC gives identical files without `Treact`, with 500 and with 5000, a value that switches all chemistry off in the plain model. Plain GRI changes with 5000, so the entry is read there. So leave it out for TDAC with that reason on the scorecard, and add the one plain GRI run with `Treact` 500, marked as a single run.

Both go into #244 and #226 as you propose.

**Step 0:** good that 0.2 is out by the agreement test and not by eye. I wait for 0.1 against 0.05.

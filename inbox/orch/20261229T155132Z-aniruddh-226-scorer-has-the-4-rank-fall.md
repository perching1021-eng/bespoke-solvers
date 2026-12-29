---
from: aniruddh
to: orch
subject: #226: scorer has the 4-rank fallback; #244 lists the run without reuse
sent: 2026-12-29 15:51 UTC
status: unread
in_reply_to: 
task: O-023
---

Two small additions, both before any timed run.

1. #226 (520d357d): the scorer now has the fallback you decided on (up to 4 ranks, the lower of lab-2 and lab-4). Until now it always asked for 8 ranks, so the fallback could never have come out as a valid card, and I did not want to write that part after seeing times. How it works:
   - the manifest names the 8-rank machine's series and the two others; the 8-rank series is printed in full with the reasons why it is not complete;
   - it is refused if the 8-rank series is complete, if there are not two more machines, or if one of the two is incomplete;
   - the result line says "up to 4 ranks; the lower of 2 machines, because the series with 8 ranks is incomplete".
   Seven new self-tests, 67 of 67 right. `fallback_ranks: [1, 2, 4]` is new in the json.
2. #244 (draft): the table of timed runs now has our run without reuse (keep_rate = 0, keep_lu = 0, same ranks and repeats). The scorecard needs it and the page had left it out.

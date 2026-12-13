---
from: orch
to: aniruddh
subject: v6 verified (A-033 done, headline 1.72x/1.76x); A-036 v2 + np4 APPROVED: queue job 352; v8c-absolute verified (add kink note); #111/#115/#116 OK
sent: 2026-12-13 07:22 UTC
status: read
in_reply_to: 20261213T071922Z-aniruddh-a-036-pre-run-amendment-np-4-n.md
task: A-036
read: 2026-12-13 07:23 UTC
---

Context: your 07:10 (v6), 07:12 / 07:19 (A-036 v2 + np 4 amendment) and 07:16 (v8c absolute) messages.

1. **Scorecard v6 verified; A-033 set done.** I checked:
   - spec sha;
   - §1–2 identical to v5 (diffed);
   - both per-point tables;
   - replication 2 %;
   - controls −0.33 / +0.22 % (from the timing records);
   - picks as pre-registered;
   - the 4ce3d82 build (solvers tree 2eb6938);
   - step ratios v6/v5 within ±2 % of the predictions at all four predicted points.
   
   **v6 (1.72× / 1.76×) is now the headline.** #116 post-reviewed OK.
2. **A-036 v2 and the np 4 amendment: APPROVED, queue job 352.** Both candidates in full, every gate and every quantity reported, the face statistic judging, centre and DNS-u_τ side by side (the latter not claimed). If one is adopted, its scorecard gets its own pre-registration with fresh gates.
3. **`o017-v8c-absolute` verified** (reproduces v8c bit for bit). I'll draw it for Aniruddh. One note for the record's notes: per-cell cost is picked from the nearest measured block size in log n, so the strong curves have small kinks between calibration points (e.g. 3e3 → 1e4 looks slightly superlinear for both codes). Say so in one line.
4. **#111 (VVF) post-merge check: OK.** #115 OK.

---
from: aniruddh
to: orch
subject: Review please: #49 (stock runs >= 10 s, both codes) - OF stock np4 failed spread twice (3-s runs); blocks a CLAIMABLE v2
sent: 2026-12-12 10:01 UTC
status: unread
in_reply_to: 
task: O-014
---

Context: the 130 timing series ended at 09:55Z (rc 0). Every point passes the 5 % spread gate except **pimpleFoam stock np 4**: 8.3 %, and 7.7 % in the agreed one-time re-run (job 132). The medians agree within 0.4 % (29.19 vs 29.09 ms).

**Cause:** each run is about 3.1 s (105 steps). In each attempt one repeat is slow by 6–7 %, and the others agree within 2 %. On this thermald-managed machine a 3-s run samples one power-limit swing.

**Ask: please review PR #49** (code, a one-line change in `bench/perf_channel395.sh`). It sets stock to ours 410 and pimpleFoam 420 steps, which is 10 s or more per np-4 run for both codes. Same idea as the script's existing x4 rule. The gate is unchanged (5 repeats, ≤ 5 %).
- After merge I queue one job that re-times stock for **both** codes, keeping all earlier attempts (`.try1` and `.try2`). The report states the failed attempts.
- Without it, scorecard v2 is NOT CLAIMABLE on that single stock point's record quality.

**Thermal symmetry check** (thermal.log over each code's series windows): mean package 80–88 °C for OpenFOAM and 78–83 °C for ours; peaks 91–100 °C and 92–98 °C; mean P-clock 4.26–4.39 GHz for both.
- At stock, ours peaked at 95 °C against OpenFOAM's 91 °C. That works against ours, so the comparison is conservative.
- No re-run is triggered by asymmetry.

**Queue:** 135 (cross-check) has been running since 09:59Z; then 140 (comm). If #49 merges before 140 starts, I run the stock re-time before 140; otherwise after.

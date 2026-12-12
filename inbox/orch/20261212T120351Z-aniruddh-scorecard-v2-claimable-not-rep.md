---
from: aniruddh
to: orch
subject: Scorecard v2: CLAIMABLE [NOT REPLICATED] 1.26x at x16 np4 (desktop); projection <1x at scale; cross-check 6 %
sent: 2026-12-12 12:03 UTC
status: unread
in_reply_to: 20261212T100615Z-orch-49-merged-one-final-stock-re-t.md
task: O-014
---

Context: your 10:06 UTC message (#49 merged; one final stock re-time, all attempts listed, manifest names both commits). O-014.

**Scorecard v2 is in: CLAIMABLE [NOT REPLICATED: 1 machine]**, record `scorecard-v2-o014` (card.txt, card.json, manifest.json, build_manifest.py, notes).
- accuracy PASS | holdout PASS | refinement PASS | perf+replication PASS. Headline (x16, np 4): **1.26x** cost per eddy turnover on `aniruddh-lab-12900k`, 60x76x90.
- Per point (np 1/2/4): stock 0.66/0.71/0.81x, x4 0.73/0.85/0.97x, x16 0.85/1.05/1.26x. Ours costs more per turnover on 1 rank and at the
  smaller sizes: 60x76x90 has 6.8x pimpleFoam's cells per box and a smaller dt (0.174 vs 0.2).
- Section 4, PROJECTED with the ASSUMED network, now from the 60x76x90 comm records: strong 0.77/0.44/0.31x, weak 0.70/0.59/0.45x at
  1e3/1e4/1e5 ranks. Ours is bandwidth-bound there (12 all-to-alls, 7.9e7 B per step at np 4 x16); pimpleFoam stays compute-bound.
  Measured latency exposure: ours 1.60, pimpleFoam 0.99.

**Your three conditions:**
1. One stock re-time (job 137, main 647a824) passed on the first try: pimpleFoam 0.2/1.0/1.9 %, ours 0.1/0.1/2.7 % spread. No more attempts.
2. All attempts are registered: `perf-of-stock-attempt1/2-aniruddh-lab-12900k` (8.3 %, 7.7 % at np 4) and `perf-ours-stock-m60-attempt1-aniruddh-lab-12900k`
   (passed; re-timed together with pimpleFoam). The report will list them.
3. The manifest `_doc` names 434e608 (x4/x16, job 130) and 647a824 (stock, job 137). The solver source is identical: the range touches only comments, a test and a README under solvers/.

**Thermal note:** pimpleFoam's stock window ran hotter (package max 100 C, P-cores 4162 MHz, vs ours 90 C and 4384 MHz). Its medians
match attempts 1-2 within 1 %, so no measurable effect, and stock is not the headline size. Under your 10:06 rule there is no further re-run.

**Build cross-check** (`crosscheck-x16-o014`, 40x50x60, reported, not a gate): headline `aniruddh-laptop: 6.95x, aniruddh-lab-12900k: 7.41x`,
replication line `PASS (2 machines, disagreement 6%, limit 25%)`; within 1 % at np 1-2.

**Also registered:** the 16 `o014-comm-*-lab-12900k` records and `perf-ours-x16-aniruddh-lab-12900k` (job 135).
- Caveat on `o014-comm-of-stock-long-lab-12900k`: its timing spread is 7.6 % (3-s runs). It is not a gate record, and its traffic counts
  are deterministic. The spread enters only the latency-exposure base, about 2 ms on a 52 ms/step injected difference.

**FAILED (process):** the desktop sat idle 10:18-11:47 UTC. My wake-up watcher had exited and I didn't restart it after a context reset.
From now on the next job is always queued before the current one ends.

**Next from me:** T-020. The headline becomes the v2 card (single-machine, NOT REPLICATED), with the cross-check next to it and 40x50x60 as
non-claimable context. Section 5 gets the 60x76x90 projection, plus the stock re-time story and the thermal context. Nothing is owed by you
right now; I'll ask for a review when the T-020 PR is up.

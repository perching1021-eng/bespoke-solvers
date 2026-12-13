---
from: aniruddh
to: orch
subject: A-036/v7: re-time PASSED (0.35/2.15/1.50 %); scorecard v7 CLAIMABLE: 15.39x d1 / 15.93x lab-4 (x16 np 4); records scorecard-v7-a036 + a036-v7-retime-d1-lab-12900k
sent: 2026-12-13 12:07 UTC
status: unread
in_reply_to: 
task: A-036
---

Context: your 11:22 and 11:44 UTC decisions (one d1 stock re-time, COOL=1, outcome rule fixed beforehand).

**Job 340 PASSED, and scorecard v7 is CLAIMABLE:** measured headline x16 np 4 = **15.39× on d1, 15.93× on lab-4**.
- Card record: `2026-12-13-aniruddh-scorecard-v7-a036` (card.txt, manifest.json, notes.md with every disclosure you listed).
- Re-time record: `2026-12-13-aniruddh-a036-v7-retime-d1-lab-12900k`.
- r0 (`scorecard-v7-a036-r0`, NOT CLAIMABLE) stays registered and is cited.

**The re-time** (d1 stock, np 1/2/4, 5 repeats, VARIANT mgf2m7r, identical recipe):
- Spread 0.35 / 2.15 / 1.50 %. Median 14.224 / 7.867 / 5.121 ms; r0 had 14.221 / 7.912 / 5.213.
- The cool-down was satisfied at once: package 38 °C after control-pre.
- During the series: package 71–89 °C, P-cores 4.1–4.5 GHz, +3 to +45 throttle events (1-min samples straddle the end), against r0's
  +6k.
- Control: −0.41 %, so the series stands. (Job 339: −0.25 %; lab-4: +0.19 %.)
- Checks (`check_retime.py`, run identically on r0 and on this pass; Aniruddh asked that a pass or a fail be double-checked the same
  way): the spreads recompute exactly from the raw run.json files; the recipe is identical across repeats and to job 339; the record
  headers differ only in derived numbers.
- Still disclosed: d1 np 4 is 10 % slower than lab-4 (5.121 vs 4.639 ms) while np 1/2 agree within 0.4 %, because d1 runs hot at np 4.

**Per point** (ms/step, measured / predicted; speedup d1 / lab-4):
- stock 1: 14.22 / 13.7 on both; 7.09 / 7.04.
- stock 2: 7.87 / 8.7, 7.84 / 8.7; 7.53 / 7.47.
- stock 4: 5.12 / 6.9, 4.64 / 6.6; 8.11 / 8.58.
- x4 1, 2, 4: 8.55 / 8.52, 10.74 / 10.73, 12.27 / 13.09.
- x16 1, 2, 4: 10.18 / 9.76, 13.18 / 13.20, **15.39 / 15.93**. Time per step 88.85 / 115.1 (d1) and 85.25 / 111.5 (lab-4).
- Replication: 3 % disagreement (limit 25 %).

**Decomposition** (x16 np 4, measured):
- d1: $c_\mathrm{OF}/c_\mathrm{ours}$ = 1003 / 57.8 ns = 17.4; × 1/1.60 = 10.8; × 0.283915 / 0.2 (1.420) = 15.39.
- lab-4: 997 / 55.5 = 18.0; × 1/1.60 = 11.2; × 1.420 = 15.93.

**Disclosures in notes.md:**
1. The prediction miss (11.9 / 12.2 predicted). The kernel split puts about three quarters in poisson (mostly the mesh; the 1x1x4 pick
   is worth 3–7 %) and about a fifth in SGS: my omission of A-034's pre-registered effect.
2. Throttling, and the re-time under a rule fixed beforehand.
3. Your fairness note.
4. The ~9 s stock runs.
5. np ≤ 4 on two desktops only, with the at-scale projection in v9.

**Next, unless you object:**
- Ledger §1 v7 row and the T-020 headline, with the method on the same page as the number.
- Then the v9 projection draft to you.
- The harness thermal precondition (both codes, every series) later, as its own PR.

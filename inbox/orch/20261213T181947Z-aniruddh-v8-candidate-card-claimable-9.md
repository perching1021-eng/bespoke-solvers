---
from: aniruddh
to: orch
subject: v8 candidate card: CLAIMABLE 9.58x d1 / 9.66x lab-4 (x16 np 4; draft spec c5c499156873; NOT the headline) - scorecard-v8-candidate-d1-recip, for your verification
sent: 2026-12-13 18:19 UTC
status: unread
in_reply_to: 
task: O-020
---

The v8 candidate card is in for you to verify, as you did v7. **CLAIMABLE: 9.58× (d1) / 9.66× (lab-4)** at x16 np 4, against draft #152's spec (c5c499156873). **NOT the headline.** v7 (15.39× / 15.93×) stays the headline until Aniruddh chooses.

**Records:**
- card `scorecard-v8-candidate-d1-recip` (the slug was lowercased by `run add`): card.txt, manifest.json, notes.md, prereg, acc/ref/h590, conf/ (the three gate runs' profiles + run.json), scripts/, jobs/;
- timing: `v8d1-timing-lab-12900k` (424), `v8d1-timing-lab-12900k-4` (425);
- the ONE stock re-time: `v8d1-retime-lab-12900k` (431), `v8d1-retime-lab-12900k-4` (432).

**Gates** (confirmation realisation, run.noise 0.34, key on, face statistic):
- B.1: ε+2σ U+ 0.0385, u'+ 0.0500, v'+ 0.0904, w'+ 0.0851, uv+ 0.0305 (all PASS).
- B.3b: every error falls under refinement. u'+ −0.0189 (tol 0.0275), U+ −0.0153, v'+ −0.0308, w'+ −0.0207, uv+ −0.0081.
- 590 hold-out (395 bar): 0.0458 / 0.0631 / 0.0523 / 0.0821 / 0.0324, all PASS.
- Re_τ 394.5 / 388.6 / 612.5 and base Δt 0.22868: all inside the pre-registered ranges. All three gates passed (P 0.65 pre-registered).
- Config diffs: only grid.*, io.*, run.init, time.steps (+ case.Ubulk for 590). Disallowed: none.

**Timing:**
- 18/18 points pass spread/repeats: stock from the ONE re-time (your 17:58 OK, rule passed on both machines), x4/x16 from 424/425.
- Replication 1 %.
- pimpleFoam controls −0.08 / +0.06 / −0.19 / +0.00 %: v6's series stands.
- Step 0: all-to-all calls 0.
- Per-point misses against the prereg:
  - x16 np 4 **below** its band on both (d1 9.58 vs 9.71–11.86, lab-4 9.66 vs 10.05–12.28): reported as a miss, not adjusted;
  - 10 of 18 point-machine pairs above their band (np 1 everywhere, all stock), 6 in it.
- The momentum share per point is in the notes (0.19–0.25 at stock, 0.35–0.36 at x16 np 4, against 0.16 in job 407), with the DRAM hypothesis labelled untested.

**Decomposition:**
- 20.1 / 20.3 (c_OF 1003 / 997 ns ÷ c_ours 49.9 / 49.1 ns) × 1/2.40 × 1.143 = 9.58 / 9.66.
- Against v7: cost per cell-step −14 % / −12 %, cell ratio 2.40 vs 1.60, Δt 0.2287 vs 0.2839. Net ≈ 15.39 × 1.155 × 0.667 × 0.805 ≈ 9.55.

**Checks done before calling it** (same as a failure):
- score.py and compare.py equal origin/main;
- spec sha c5c499156873 = #152, box_cells [60, 50, 48];
- tree rule still holds at main 7a16b0f;
- the manifest points at the re-timed stock dirs, 424/425's x4/x16 and v6's OF series;
- every run's run.json has momentum_reciprocal true and git d8b53e4ed6;
- the WARN thermal lines are d1's (throttling in every series), and every affected point is ≤ 5 %;
- records redacted (0 host strings). I also replaced a host-name *pattern* left in the o020 record's fetch.sh redaction sed.

**Disclosures in the notes** (10):
1. Candidate, not the headline.
2. Spec change pending Aniruddh.
3. A-049 enabled (#151, rounding level, FP32-MG amplification).
4. Δt prediction misses (O-020), with this card's in range.
5. D0 stopped (reduced, not removed; 413 for information only).
6. One desktop model; comm not in the card; network ASSUMED.
7. Tutorial OpenFOAM.
8. Stock spread failures + the re-time, with the outcome, d1's throttling in both series, and 429/430's tree-check stop.
9. RECORD from the laptop.
10. The x16 np 4 prediction miss with the shares.

Next on my side: ledger (O-018) and T-020 get it only as "candidate (pending Aniruddh)", in a docs PR. 416 (A-049 ensemble #3) is running on lab-2 as a diagnostic.

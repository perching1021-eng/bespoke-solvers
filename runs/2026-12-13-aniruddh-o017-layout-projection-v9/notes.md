# O-017 projection v9: v8c's model on scorecard v7's box mesh 40x50x48 (PROJECTED, network ASSUMED; O-002 open)

_Reviewed by orch (12:17 UTC): OK to register after four fixes, all in: the compute-only ratio corrected to 15.3; jobs 354/355 registered and cited; the full-calibration sensitivity row; decision B's 8 cells._

**Question.** v7's mesh at the target scale: pimpleFoam / ours cost per unit simulated time at $p = 10^3$–$10^6$, strong (1e9
pimpleFoam cells) and weak (4 boxes per rank). The v7 pre-registration requires this before any at-scale statement (A-036). Orch's
terms are at 10:38 UTC: job 354 is the primary calibration, v7's timing records are the cross-check, and the exposure gets sensitivity
rows.

**What changed from v8c** (`o017-layout-projection-v8c`), and nothing else (`proj.py` = `results/a037/v9proj.py`):
1. ours' `box_cells` [60,76,90] → [40,50,48] (spec #120). The strong problem is still 1e9 pimpleFoam cells = 16 667 boxes, so ours
   has 1.6e9 cells instead of 6.84e9. Weak scaling stays at 4 boxes per rank.
2. **Calibration:** v8c's own fit (`geometry.calibrate` per sized block, mpicount records, long − short), applied to the same block
   set re-measured on the new spacing.
   - Blocks: Ny 50, dx 4/40, dz 2/48; b8 … b96 on 2x1x2, plus x22 = the v7 x16 mesh on 2x1x2.
   - Runs: lab-2 job 354, record **`o017-v9-calib-lab-12900k-2`**; the v7 binary and keys; 3 interleaved rounds plus 1 short run.
3. dt.ours = 0.283915126: the window mean of the confirmation base run (`a036-c1-confirmation-noise029`), the same as v7's card.
4. **Multigrid spans** ('chosen', v5's rule), recomputed for 40x48 boxes (`results/a037/v9_span.py`): strong 1.000–1.004 up to 1e5,
   then 1.017 and 1.087; weak 1.000. They are self-checked against the solver's chooser on step 0's grids.

**What stays from v8c:**
- the model (`results/wt-model`, 20bd4ce);
- pimpleFoam's calibration and its dt 0.2;
- the network (ASSUMED);
- the multigrid messaging (`mg_measured.json`);
- ours' latency exposure 1.137 as the primary value (v8b's rule: the larger stock value).

**Latency exposure, re-measured.** It was re-measured on the v7 mesh by lab-2 job 355 (record **`o017-v9-mg-exposure-lab-12900k-2`**,
v8b's recipe):
- stock 1.108 (5 rounds, 1.105–1.127);
- x16 1.048.

It is shown as a sensitivity row next to v8b's rows (1.084 other machine, 1.224 largest round) and the 2.0 stress row.

**Cross-check of the calibration against v7's timing records** (np 4, ns per cell per rank per step, whole step):

| cells / rank | v7 d1 (1x1x4) | v7 lab-4 (1x1x4) | calibration on lab-2 (2x1x2) |
|---|---|---|---|
| 24 000 (stock) | 213.4 (re-time job 340; r0: 217.2) | 193.3 | ~220 (between b16 236.0 and b32 193.8) |
| 96 000 (x4) | 199.7 | 184.8 | ~201 (between b36 199.2 and b48 203.2) |
| 384 000 (x16) | 231.4 | 222.0 | 234.3 (x22) |

v7's records come out 1–12 % cheaper than the calibration at matching cells per rank, so the calibration is conservative for ours. The
gap is a sanity bound, not a correction: the calibration blocks run 2x1x2 under the profiler, while the timing runs use 1x1x4 slabs
without it.

**Result:** `proj.md` / `proj.json`.
- Strong: 12.5 (1e3), 11.1, 7.1, 6.3, 4.4 (1e5), 4.3, 4.8 (1e6). Ours is compute-bound up to 1e4, bandwidth-bound at 3e4–1e5 and
  latency-bound above.
- Weak: 10.6–10.7 at every p (4 boxes per rank = 384,000 cells, calibration point x22 = the v7 x16 block itself).
- v8c (60x76x90): strong 1.41 … 1.84; weak 1.36.
- The exposure sensitivity moves strong scaling at 1e5–1e6 by up to 5 % (1.084–1.224) and by up to 34 % at stress 2.0. Weak scaling
  moves by at most 0.5 % across 1.084–1.224, and by 3–4 % at stress 2.0.

**Correction before release (found about 12:10 UTC, before this was sent or registered).** The first draft gave weak 9.2. The model takes ours'
weak boxes per rank from the largest calibration point (`geometry.project`: `big = max n0`). In v8c that was x16, at 4 boxes per rank.
v9's block set adds b96 (460,800 cells per rank), which is larger than x22 (384,000), so ours' weak problem silently became 4.8 boxes per
rank against pimpleFoam's 4. The weak projection now uses the calibration without b96, which makes x22 the largest point: exactly 4
boxes per rank, asserted in `v9proj.py`. Strong is unchanged, because it keeps every point. The draft's table is kept as
`proj-bug-weak4.8.md`.

**Check that dropping b96 changed only the box count** (orch item 3). The full calibration with b96 kept, and the weak k forced to 4
boxes per rank (a local override in `v9proj.py`: `best_grid` called with k = 4p), gives the same weak row to 4 digits
(maximum relative difference 0.0000). At 384,000 cells per rank, both pick the calibration point x22. The row is in `proj.md`.

**Decision B** (Aniruddh, 13 Dec; ADR-0009 amendment 3; the table is in `proj.md`, laid out as `o017-v8c-decisionb-networks`).
**All 8 cells pass:**

| network | kind | R(1e6) | ≥ 1 | R(1e6)/R(1e5) | ≥ 0.85 |
|---|---|---|---|---|---|
| injection | strong | 4.77 | PASS | 1.09 | PASS |
| injection | weak | 10.63 | PASS | 1.00 | PASS |
| bisection | strong | 4.77 | PASS | 1.09 | PASS |
| bisection | weak | 10.63 | PASS | 1.00 | PASS |

- The bisection rows equal the injection rows. The bisection model charges only all-to-all traffic, so for a halo-only code (ours on
  the multigrid route, and pimpleFoam) it is not independent evidence.
- For information only, outside the rule: under the exposure-2.0 stress row, R(1e6)/R(1e5) is 0.91 (strong) and 1.00 (weak), and
  strong R(1e6) is 3.15.

**Projection against measurement** (weak, $p = 10^3$, from `proj.json` → `abs`). The v7 card measures 15.39× / 15.93× at the weak block
(x16 np 4, 384,000 per rank, one desktop); the projection gives 10.7×. The model's parts per step explain the gap:

| | ours ms | pimpleFoam ms |
|---|---|---|
| compute | 87.2 | 937.3 |
| latency | 5.9 | 17.8 |
| bandwidth (network ASSUMED) | 46.5 | 96.1 |
| total | 139.7 | 1051 |
| card, x16 np 4, d1 / lab-4 | 88.9 / 85.3 | 963 / 957 |

- Both codes' projected compute matches their measured desktop step within 3 %.
- The gap is the inter-node traffic the desktop does not have. Halos and multigrid messages across the ASSUMED network are 52 ms,
  37 % of ours' projected step; pimpleFoam's are 114 ms, 11 % of its step. Ours' compute is 11× cheaper, so the network costs it a
  larger share.
- The compute-only ratio is $(937.3/0.2) / (87.2/0.2839) = 15.3$, against the card's 15.39× / 15.93×. The rest of the gap down to
  10.7× is the ASSUMED network. (The draft's 17.1 divided pimpleFoam's total by ours' compute; orch caught it at 12:17 UTC.)
- The at-scale statement therefore rests on the ASSUMED network until O-002.

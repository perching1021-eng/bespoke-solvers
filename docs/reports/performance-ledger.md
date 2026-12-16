# Performance ledger: what was gained, and through what (O-018)

_O-018. First full version 2026-12-12 18:20 UTC. orch built Aniruddh's PDF from it at ~10:52 UTC 14 Dec (v9 headline); edits after that are
corrections from the external re-audit of main @ 88c9bb35 (14 Dec, A-060), and §7, its bug-fix batches; then host6 (15–16 Dec),
A-071's defaults and v11b (16 Dec, Aniruddh's decisions). Every number cites a
run record in the same row. (No row is left marked **record: MISSING**: each such number was registered or dropped on 13 December,
before the PDF.)_

**How to read it**
- **Records** are directories under `.collab/coord/runs/`, cited without the `2026-12-1x-aniruddh-` prefix. `collab.py run add` cuts names
  at 40 characters, so some directories are truncated (e.g. `o016-timers-last-x16-m60x76x90-lab-12900`); `*` stands for a family.
- **Machines:** laptop = `aniruddh-laptop` (i5-12450H); d1 = `aniruddh-lab-12900k` (i9-12900K); lab-2 = `aniruddh-lab-12900k-2` and lab-4 = `aniruddh-lab-12900k-4` (same model).
- **MEASURED** numbers come from runs. **PROJECTED** numbers come from `bench/model` with an **ASSUMED** network and are kept in §4 or
  marked as such. A **component effect** is an internal change of our solver's cost, not a speedup against pimpleFoam.
- **Cost ratio** = pimpleFoam ÷ ours, per unit of simulated time (ADR-0005). Above 1 means ours is cheaper.
- A speedup against pimpleFoam is quoted only from a `bench/score.py` card that says CLAIMABLE (CLAUDE.md rule 5, ADR-0007).
- **Every speedup names its baseline.** The headline (§0) is vs OpenFOAM with the tutorial's settings and **fair timing** (external
  review ITEM 1). Its baseline ladder lists stock and tuned too. Those rows were measured with v8; there is no v9 card against stock or tuned OpenFOAM.
- **Stock tutorial timing** means the openfoam.com `pimpleFoam` tutorial's settings timed as shipped: its `fieldAverage1` function object
  on, `runTimeModifiable true`, and each step's log through `tee`. Every §1 row up to v8, the per-point tables, and the §4 projections
  are vs stock tutorial timing, as they are labelled. The cards are kept as they were scored.

## 0. The headline (Aniruddh's decision, 2026-12-14 ~10:50 UTC, relayed by orch: "Switch to v9.")

**11.29× (lab-4) / 11.28× (lab-2) vs OpenFOAM (tutorial settings, fair timing), on 60×50×48 (cell ratio 2.40), CLAIMABLE, replicated.**
- **Where it comes from.** x16, np 4, measured. Record `scorecard-v9-d1-levers-ofhyg-a2`, spec 559e65a1eaf3; orch recomputed it independently from the raw runs at 10:47 UTC.
- **Configuration.** v9 is D1 plus the merged levers A-046 (FP32 RK tendencies), A-050 (division-free projection) and A-051 (fused RK stage), with A-049 (`momentum.reciprocal`, main's default).
  - A-046, A-050 and A-051 are **opt-in keys** (default off). They were set on in every ours run of the card, and the card's gates ran with them on.
- **Replication.** Replicated on 2 identical machines (same model), lab-4 and lab-2, with 0 % disagreement (limit 25 %). d1 was under its board-sensor thermal STOP when v9 was timed, so lab-2 replaced it (orch, before any timing result).
- **v9 passed on its second attempt.**
  - Attempt 1 (`scorecard-v9-d1-levers-ofhyg`) is NOT CLAIMABLE and stays registered: two timing points failed the 5 % spread rule.
  - Aniruddh then overrode the pre-registered no-retry rule (~07:05 UTC).
  - A pre-registered diagnosis (Phase A, `v9a2-phasea-*`) chose two procedural fixes, applied identically to both codes on both machines: ASLR off (`setarch -R`) and a 60 s pre-burn on the run's cores before every repeat.
  - Every series of both codes was then re-timed (Phase B: `v9a2-phaseb-*`, controls `v9a2-ctl-np8-*`). All 36 points are within 5 %, and the pre-registered prediction hit 14 of 15 items.
- **The step from v8 is the levers, not the procedure.**
  - lab-4: v8 measured 9.22×; v9 attempt 1 measured 11.17× under the old procedure (not claimable); attempt 2 measured 11.29×.
  - So the levers give about +21 % and the procedure change about +1 % (lab-2: 11.07 → 11.28, +1.9 %).
  - Under the new procedure pimpleFoam's median time per step moved by −0.7 % (x16 np 1) to +2.25 % (x16 np 4) on lab-4, and by −1.5 % (x16 np 1)
    to +3.6 % (x4 np 1) on lab-2: slower at 16 of the 18 points, faster at x16 np 1 on both machines (per point, attempt 2 against attempt 1,
    from the two cards' manifests). Ours at x16 np 4 ran 1.2 % slower on lab-4 and 0.2 % faster on lab-2.
- **After the external re-audit's bug fixes (§7)** the headline stands. Batches A, B, D, E and F leave it unchanged (bitwise, or re-scored with the same
  verdict and speedups). **Batch C has no measurable effect on it.** With the corrected CFL at `time.cfl=1.0` (Aniruddh's decision, no re-time), the
  window-mean Δt moves by +0.63 / −0.77 / −0.79 % on the three gate runs, within the 0.67 % realisation noise. No exchange or reduction was added, so time per step
  is not expected to move. All three gates PASS (`a063-regate-v9keys-lab-12900k-4`). v9a2 stays the headline: it was measured with the old controller, and the corrected one gives the
  same Δt within noise. The pre-registered Δt −7 % was MISSED (§7).
- **Previous headline: v8** (`scorecard-v8-ofhyg`, Aniruddh ~04:15 UTC 14 Dec): 9.13× (d1) / 9.22× (lab-4) vs fair timing, still CLAIMABLE and replicated.
- **"Fair timing"** (external review ITEM 1, records `item1-ofhyg-retime-d1`, `item1-ofhyg-retime-m4`): the tutorial's settings and
  numerics, timed without the tutorial's per-step `fieldAverage1` function object, with `runTimeModifiable false`, and with the log written
  to a file instead of `tee`. Paired x16 np 4 fair/stock: 0.954 (d1), 0.953 (lab-4).

**Baseline ladder** (ADR-0004 rule 2: a claim names its baseline and links both stock and tuned). x16, np 4. Machines: v9 lab-4 / lab-2; v8 and
v7 d1 / lab-4. Every card is CLAIMABLE and replicated. **v9 has only the fair-timing card.** There is no v9 card against stock timing and no v9 tuned
comparison. The stock and tuned rows below were **measured with v8 (and v7)** and are not scaled to v9.

| OpenFOAM baseline | **v9**, D1 + A-046/A-050/A-051 (the headline) | v8, D1 60×50×48 + `momentum.reciprocal` (previous headline) | v7, C1 40×50×48 (earlier result) |
|---|---|---|---|
| stock tutorial timing | not scored | 9.58× / 9.66× (`scorecard-v8-candidate-d1-recip`) | 15.39× / 15.93× (`scorecard-v7-a036`) |
| **fair timing (hygiene), the headline baseline** | **11.29× / 11.28×** (`scorecard-v9-d1-levers-ofhyg-a2`) | 9.13× / 9.22× (`scorecard-v8-ofhyg`) | 14.67× / 15.20× (`scorecard-v7-ofhyg`) |
| tuned, primary rule (fair timing + decomposition D\*) | no v9 comparison | 8.90× / 8.99× (`scorecard-v8-candidate-d1-recip-vs-tuned`) | 14.30× / 14.82× (`scorecard-v7-vs-tunedof`) |
| tuned S1: C4 = + pFinal relTol 0.05 (the A-009 precedent rule) | no v9 comparison | 7.26× / 7.34× (`scorecard-v8cand-vs-tunedof-s1-c4`) | 11.66× / 12.10× (`scorecard-v7-vs-tunedof-s1-c4`) |
| tuned S2: C8 = + nCorrectors 1 (point-estimate rule) | no v9 comparison | 7.61× / 7.69× (`scorecard-v8cand-vs-tunedof-s2-c8`) | 12.24× / 12.67× (`scorecard-v7-vs-tunedof-s2-c8`) |

**How to read the tuned rows.**
- The tuned search was pre-registered: `results/oftuned/prereg-item2.md` and its 20:57 UTC amendment, both sent to orch before any
  accuracy result.
- Under its primary accuracy rule no numerics configuration passed, and stock OpenFOAM fails that rule against itself. The rule is
  degenerate for OpenFOAM: its single-realisation 2σ already exceeds the 0.01 margin, so no numerics change could ever pass (orch's reading,
  2026-12-14).
- So the primary "tuned" row changes only the decomposition: D\* = (2 1 2) at np 4, (1 1 2) at np 2. Its x16 headline point is
  unaffected, but its stock-size points are up to ~3 % generous to ours.
- **S1 is the meaningful tuned reading:** C4, pFinal relTol 0.05, judged by the A-009 precedent rule. On the D1 mesh **with v8** it is
  **7.26× / 7.34×**. There is no v9 measurement. S2 (C8) is shown for completeness.
- The records behind the tuned rows:
  - screen `item2-oftuned-screen-m2`; accuracy `item2-oftuned-accuracy`;
  - series `item2-oftuned-series-{dstar,c4,c8}-{d1,m4}`: paired tuned/fair 0.9756 / 0.9755 (D\*), 0.794 / 0.797 (C4), 0.834 / 0.833 (C8).
- **Collectives** (`item2-oftuned-mpicount-d1`; x16 np 4, Allreduce per step): stock 413, D\* 417, C4 99.5, C8 435. The review's
  expectation of 25–35 for a tuned OpenFOAM was not reproduced.
- A rebuilt OpenFOAM does not change the baseline:
  - `-march=native` is accuracy-equivalent and runs at native/Opt 0.997 at x16 np 4, so it is not adopted (rule ≤ 0.97);
  - the SPDP build fails its pre-registered solve check.
  - Records `a058-of-builds-checks-m2`, `a058-native-eval-m2`.

**Disclosures that travel with the headline number (v9).**
1. **Refinement is clean:** on the v9 card every error falls under refinement, including $u'^+$ (−0.0077; $k\sigma$ 0.0248).
   v8's card showed the same: $u'^+$ −0.0189, tol 0.0275, on its confirmation realisation. That is the reason for D1 over v7's C1 (below).
2. **Second attempt, with a fixed timing procedure** (above). Attempt 1 stays registered as NOT CLAIMABLE.
   - Attempt 2's card names every disclosure Aniruddh listed: attempt 1, the override, Phase A with its rule amendment, the fixes, the prediction, d1, the 483/484 parse failure, the re-time and the np 8 curves.
3. **Procedure caveats:**
   - **ASLR.** With ASLR off, lab-4 still had single slow repeats at an unchanged clock (≤ 5 %), so ASLR is not shown to be the cause.
   - **Pre-burn.** It gives a reproducible warm start, not the PL1 steady state.
   - **Setup gap.** pimpleFoam's case setup (blockMesh, decomposePar) runs after the burn and lets its power budget partly refill. That favours pimpleFoam.
   - **np 8.** The np 8 curve points stay noisy (5.9–21.8 %) and are not on the card.
4. **One desktop model, np ≤ 4:** two i9-12900K machines. Nothing here is measured at scale. The at-scale numbers are PROJECTED with an
   ASSUMED network (§4). They are not re-derived for v9.
5. **Opt-in levers:** A-046, A-050 and A-051 are opt-in keys, set on in the card's runs; main's default leaves them off. Making them the default is Aniruddh's choice. A-049 is main's default.
6. **Tutorial numerics:** OpenFOAM keeps the tutorial's discretisation and solver settings in the fair row.

**v8 (the previous headline) disclosures**, kept as they were:
1. **Refinement is clean:** under refinement every error falls, including $u'^+$ (−0.0189, tol 0.0275, on the confirmation realisation;
   O-020's three D1 selection runs pooled −0.0036).
2. **d1 thermal WARNs:**
   - 6 on the card, all on d1's series (3 ours, 3 OpenFOAM); d1's package throttle count rose inside each series: +12,568 events on ours'
     (stock +7900, x4 +311, x16 +4357; see §1 notes) and **+15,081 on OpenFOAM's** (stock +1877, x4 +3596, x16 +9608;
     `scorecard-v8-ofhyg/card.txt`). Throttling OpenFOAM's series biases d1's speedups up; throttling ours biases them down.
   - Throttling slows the series it hits. lab-4 has no warnings, and its 9.22× agrees with d1's 9.13× within 1 %.
3. **The x16 prediction missed:**
   - pre-registered 10.68× / 11.05× vs stock (±10 %); measured 9.58× / 9.66× vs stock, missed on the slow side (§1 notes, v8);
   - cause: A-049's step factor does not carry to x16 np 4, where `momentum` is DRAM-bound (`a046-momentum-roofline`).
4. **One desktop model, np ≤ 4:** two i9-12900K machines. Nothing here is measured at scale. The at-scale numbers are PROJECTED with an
   ASSUMED network (§4).
5. **`momentum.reciprocal` (A-049) is on** in every ours run of the card. It is rounding-level, and the card's gates ran with it on. PR #175
   makes it main's default, so main is what the headline measures.
6. **Tutorial numerics:** OpenFOAM keeps the tutorial's discretisation and solver settings in the stock and fair rows. The tuned rows are
   the pre-registered changes above.

**v7 (C1, 40×50×48) is an earlier result,** not the headline:
- 15.39× / 15.93× vs stock, 14.67× / 15.20× vs fair timing;
- caveat: it passes refinement gate B.3b in 4 of 5 independent realisations, and $u'^+$ worsens under refinement in all five (+0.011
  pooled; §1 notes). D1 removes that worsening at a cell-ratio cost (2.40 against 1.60).

**At scale (v11b.1, on the headline's mesh and configuration):** v11b.1 (§4; `o017-layout-projection-v11b1`, A-072, 16 Dec;
PROJECTED, network ASSUMED, node size ASSUMED; vs fair-timing pimpleFoam, the headline's baseline): strong 9.7× at $10^3$ ranks and
4.2× / 4.8× at $10^5$ / $10^6$, weak 8.6×, flat; Decision B passes, strong and weak, on all three gated rows. It is v11b with ours'
multigrid bytes corrected in the model (#218: the z exchanges' ghost columns, one more exchange above each agglomeration; the busiest
rank's bytes now 0.997–1.011 of the measured). v11b (published and verified; strong 4.3× / 5.1× at $10^5$ / $10^6$) is kept beside
it. Both are v11.1 recalibrated on D1 (60×50×48 boxes) with v9's levers (main's default since 16 Dec), on lab-4 (job 543): 18–23 %
below v11.1, because v9 is faster per step but D1 has 1.5× the cells per box and a 19 % smaller Δt, as on the card (v7 → v9a2, ×0.77
vs fair timing). v11 (strong 13.0× / 5.4× / 6.2×, weak 11.6×, vs stock timing) and v11.1 are on v7's mesh and its calibration and are
kept in §4.

## 1. Speedup vs pimpleFoam (scorecards only; each row names its baseline)

| scorecard (record) | mesh (ours / OF) | verdict (replication wording) | speedup at the headline point (size, np; vs stock tutorial OpenFOAM unless the row says otherwise) | per-point table | gates (acc / holdout / refinement / perf) |
|---|---|---|---|---|---|
| v0, laptop, 2026-12-11 21:16 UTC (`scorecard-v0-laptop`) | 40×50×60 / 40×50×30 | NOT CLAIMABLE (FAIL); replication INCOMPLETE, 1 of 2 machines | not quotable | `scorecard-v0-laptop/card.txt` §3 | INCOMPLETE (window minimum unset) / PASS / gate not yet in spec / FAIL (x4 np 1 spread 5.1 %) |
| null test: pimpleFoam vs itself (`o005-null-test`) | 40×50×30 / 40×50×30 | NOT CLAIMABLE (FAIL), by design | n/a: harness check, ratios 1.03 / 1.02 / 1.00 | `o005-null-test/card.txt` §3 | FAIL ($u'$, $v'$, $w'$, $uv$) / INCOMPLETE / — / FAIL (3 repeats) |
| v1, laptop, 2026-12-12 03:22 UTC (`scorecard-v1-laptop`) | 40×50×60 / 40×50×30 | NOT CLAIMABLE (FAIL); 1 of 2 machines | not quotable | `scorecard-v1-laptop/card.txt` §3 | PASS / PASS / FAIL ($u'^+$ +0.0255 > 0.0208) / FAIL (x4 np 1 spread 5.1 %) |
| refinement check, scratch (card in `results/eval/o014-ref2-check/`; result cited in `o014-ours-90x114x135`) | 60×76×90 / 40×50×30 | NOT CLAIMABLE (INCOMPLETE): no perf, no hold-out | n/a | — | PASS / INCOMPLETE / PASS / INCOMPLETE |
| **v2, d1, 2026-12-12 12:03 UTC (`scorecard-v2-o014`)** | **60×76×90 / 40×50×30** | **CLAIMABLE [NOT REPLICATED: 1 machine; quote as single-machine]** | **x16, np 4, 1.26× (d1)** | `scorecard-v2-o014/card.txt` §3 (table below) | PASS / PASS / PASS / PASS |
| build cross-check (`crosscheck-x16-o014`), laptop vs d1 | 40×50×60 / 40×50×30 | NOT CLAIMABLE (INCOMPLETE, perf-only by design); replication line PASS (2 machines, disagreement 6 %, limit 25 %) | not quotable (40×50×60 fails B.3b) | `crosscheck-x16-o014/card.txt` §3 | INCOMPLETE / INCOMPLETE / INCOMPLETE / PASS |
| v2, node bandwidth ×2, scratch spec (`scorecard-v2-sens-bw2x`) | as v2 | as v2 (measured part identical; only §4 changes) | as v2 | `card-bw2x.txt` §3 | as v2 |
| **v3, multigrid throughout, d1, 2026-12-12 23:40 UTC (`scorecard-v3-a014`)** | **60×76×90 / 40×50×30** | **CLAIMABLE [NOT REPLICATED: 1 machine; quote as single-machine]** | **x16, np 4, 0.96× (d1)**: ours 4 % slower | `scorecard-v3-a014/card.txt` §3 (table below) | PASS / PASS / PASS / PASS |
| **v4, multigrid mixed + vectorised `rhs`, d1 and lab-4, 2026-12-13 01:44 UTC (`scorecard-v4-a025`)** | **60×76×90 / 40×50×30** | **CLAIMABLE; replicated on 2 identical machines (same model), disagreement 1 % (limit 25 %)** | **x16, np 4, 1.43× (d1), 1.43× (lab-4)** | `scorecard-v4-a025/card.txt` §3 (table below) | PASS / PASS / PASS / PASS |
| **v5, v4 + A-026 + A-028 (`run.dims auto` with the node's α/β), d1 and lab-4, 2026-12-13 04:05 UTC (`scorecard-v5-a029`)** | **60×76×90 / 40×50×30** | **CLAIMABLE; replicated on 2 identical machines (same model), disagreement 2 % (limit 25 %)** | **x16, np 4, 1.51× (d1), 1.54× (lab-4)** | `scorecard-v5-a029/card.txt` §3 (table below) | PASS / PASS / PASS / PASS (gates reused from v4: same grids, bitwise-identical restarts, `a029-v5-step0-lab-12900k`) |
| **v6, v5 + A-030 + A-031 + A-032 (all bitwise identical), d1 and lab-4, 2026-12-13 07:15 UTC (`scorecard-v6-a033`)** | **60×76×90 / 40×50×30** | **CLAIMABLE; replicated on 2 identical machines (same model), disagreement 2 % (limit 25 %)** | **x16, np 4, 1.72× (d1), 1.76× (lab-4)** | `scorecard-v6-a033/card.txt` §3 (table below) | PASS / PASS / PASS / PASS (gates reused from v4: same grids, bitwise-identical restarts v5 → v6, `a033-v6-step0-lab-12900k`) |
| v7 r0, as first built, d1 and lab-4, 2026-12-13 11:36 UTC (`scorecard-v7-a036-r0`) | 40×50×48 / 40×50×30 | NOT CLAIMABLE (FAIL on one point: d1 stock np 4, ours' spread 5.7 % under package throttling); replication line PASS, 3 % | not quotable | `scorecard-v7-a036-r0/card.txt` §3 | PASS / PASS / PASS / FAIL |
| **v7, 40×50×48 boxes (cell ratio 1.60) + A-034, d1 and lab-4, 2026-12-13 12:05 UTC (`scorecard-v7-a036`)** | **40×50×48 / 40×50×30** | **CLAIMABLE; replicated on 2 identical machines (same model), disagreement 3 % (limit 25 %)** | **x16, np 4, 15.39× (d1), 15.93× (lab-4)** | `scorecard-v7-a036/card.txt` §3 (table below) | PASS / PASS / PASS / PASS (all gates rerun on the confirmation realisation, face statistic). Refinement: passes B.3b in 4 of 5 independent realisations (R1, R2, R4, R5 pass; R3 fails; R4–R5 were run after R3's result); urms+ worsens under refinement in all five, by +0.011 pooled (+0.002 to +0.016; face statistic), which exceeds the between-realisation noise of the mean (2σ ≈ 0.006); records `a042-fused-reductions-gates` (R3), `c1-r4-r5-realisations` (R4, R5) |
| v8, vs stock tutorial timing (the headline mesh, Aniruddh 2026-12-14; d1 thermal WARNs: +12,568 throttle events, see §1 notes): 60×50×48 boxes (O-020's D1, cell ratio 2.40) + A-049 `momentum.reciprocal` on, spec #152 (box_cells only; sha c5c499156873 before its merge with #166), d1 and lab-4, 2026-12-13 18:17 UTC (`scorecard-v8-candidate-d1-recip`) | 60×50×48 / 40×50×30 | CLAIMABLE; replicated on 2 identical machines (same model), disagreement 1 % (limit 25 %); stock re-timed once under a rule fixed before it ran | x16, np 4, 9.58× (d1), 9.66× (lab-4) vs stock | `scorecard-v8-candidate-d1-recip/card.txt` §3 | PASS / PASS / PASS / PASS |
| v7 vs **fair-timing OpenFOAM** (ITEM 1: no function objects, `runTimeModifiable false`, log without `tee`), d1 and lab-4 (`scorecard-v7-ofhyg`) | 40×50×48 / 40×50×30 | CLAIMABLE; replicated, disagreement 4 %; 3 d1 thermal WARNs (OF series; lab-4 clean) | x16, np 4, 14.67× (d1), 15.20× (lab-4) vs fair timing | `scorecard-v7-ofhyg/card.txt` §3 | as v7 (only the OF perf records replaced: `item1-ofhyg-retime-d1` / `-m4`) |
| v8 vs fair-timing OpenFOAM, scored before #152 merged with #166 (`scorecard-v8-candidate-d1-recip-ofhyg`, spec aed6dc8d5f11) | 60×50×48 / 40×50×30 | CLAIMABLE; disagreement 1 %; 6 d1 thermal WARNs | x16, np 4, 9.13× (d1), 9.22× (lab-4) vs fair timing | its `card.txt` §3 | as v8 |
| **v8 vs fair-timing OpenFOAM, the previous headline** (Aniruddh 2026-12-14 ~04:15 UTC until v9 at ~10:50 UTC; §0), d1 and lab-4, scored 2026-12-14 against spec 559e65a1eaf3 (`scorecard-v8-ofhyg`) | **60×50×48 / 40×50×30** | **CLAIMABLE; replicated on 2 identical machines (same model), disagreement 1 % (limit 25 %); 6 d1 thermal WARNs (lab-4 clean)** | **x16, np 4, 9.13× (d1), 9.22× (lab-4) vs OpenFOAM (tutorial settings, fair timing)** | `scorecard-v8-ofhyg/card.txt` §3 (identical to the row above but for the spec sha) | PASS / PASS / PASS / PASS (v8's gates) |
| v9, D1 + merged levers (`projection.reciprocal` A-050, `momentum.tendency_fp32` A-046, `momentum.fused_stage` A-051; main's defaults) vs fair-timing OpenFOAM, **lab-4 and lab-2** (d1 under the thermal STOP; lab-2 approved by orch before any timing result, with its own fair series), scored 2026-12-14 against spec 559e65a1eaf3 (`scorecard-v9-d1-levers-ofhyg`) | 60×50×48 / 40×50×30 | **NOT CLAIMABLE (FAIL on two spread points: lab-4 stock np 4 11.5 % after the ONE pre-registered re-time, lab-2 x4 np 1 5.5 %; both machines show two speed groups with no throttling, A-059)**; replication line PASS, 1 %; no thermal WARNs | not quotable | `scorecard-v9-d1-levers-ofhyg/card.txt` §3 | PASS / PASS / PASS / FAIL |
| v9 attempt 2, the same configuration, build and gates as v9; Aniruddh's override (~07:05 UTC 14 Dec, final attempt): Phase A diagnosis (`v9a2-phasea-*`) then a re-time of every series of both codes on lab-4 and lab-2 with ASLR off and a 60 s pre-burn before every repeat, applied identically to both codes (`v9a2-phaseb-*`, controls `v9a2-ctl-np8-*`), pre-registered with a prediction (15 items, 14 hit), scored 2026-12-14 against spec 559e65a1eaf3 (`scorecard-v9-d1-levers-ofhyg-a2`) | 60×50×48 / 40×50×30 | **CLAIMABLE**; all 36 points ≤ 5 % (max 4.72 %); replication line PASS, 0 %; pimpleFoam controls −0.14 % on both; no thermal WARNs. Caveat: under ASLR off lab-4 still had single slow repeats within 5 %, so ASLR is not shown to be the cause | **11.29× (lab-4) / 11.28× (lab-2)** at x16 np 4; **the headline since ~10:50 UTC 14 Dec** (Aniruddh). Against attempt 1 (11.17 / 11.07, old procedure), the procedure change gives +1.1 % / +1.9 %; the rest of the step from v8 is the levers | `scorecard-v9-d1-levers-ofhyg-a2/card.txt` §3 | PASS / PASS / PASS / PASS |
| v7 vs **tuned OpenFOAM**, primary rule (ITEM 2, ADR-0004 rule 2: fair timing + D\* = (2 1 2) at np 4, (1 1 2) at np 2; no numerics config passed the degenerate primary accuracy rule), d1 and lab-4 (`scorecard-v7-vs-tunedof`) | 40×50×48 / 40×50×30 | CLAIMABLE; disagreement 4 %; 3 d1 thermal WARNs (OF series) | x16, np 4, 14.30× (d1), 14.82× (lab-4) vs tuned | `scorecard-v7-vs-tunedof/card.txt` §3 | as v7 (OF records `item2-oftuned-series-dstar-d1` / `-m4`) |
| v8 vs tuned OpenFOAM, primary rule (`scorecard-v8-candidate-d1-recip-vs-tuned`) | 60×50×48 / 40×50×30 | CLAIMABLE; disagreement 1 %; d1 thermal WARNs | x16, np 4, 8.90× (d1), 8.99× (lab-4) vs tuned | its `card.txt` §3 | as v8 |
| tuned **S1** (C4 = D\* + pFinal relTol 0.05; the A-009 precedent rule; the meaningful tuned reading, §0), d1 and lab-4 (`scorecard-v7-vs-tunedof-s1-c4`; v8: `scorecard-v8cand-vs-tunedof-s1-c4`) | 40×50×48 (v8: 60×50×48) / 40×50×30 | CLAIMABLE; disagreement 4 % (v8 1 %); d1 thermal WARNs only | x16, np 4, v7 11.66× / 12.10×; **v8 7.26× / 7.34×** vs tuned S1 | `card.txt` §3 of each | as v7 / v8 (OF records `item2-oftuned-series-c4-d1` / `-m4`; paired C4/fair 0.794 / 0.797) |
| tuned **S2** (C8 = D\* + nCorrectors 1; the point-estimate rule), d1 and lab-4 (`scorecard-v7-vs-tunedof-s2-c8`; v8: `scorecard-v8cand-vs-tunedof-s2-c8`) | 40×50×48 (v8: 60×50×48) / 40×50×30 | CLAIMABLE; disagreement 4 % (v8 1 %); d1 thermal WARNs only | x16, np 4, v7 12.24× / 12.67×; v8 7.61× / 7.69× vs tuned S2 | `card.txt` §3 of each | as v7 / v8 (OF records `item2-oftuned-series-c8-d1` / `-m4`; paired C8/fair 0.834 / 0.833) |
| host6, 2-package scaling (A-068): v9 configuration (a063 keys, `NODE` grid model) vs fair-timing OpenFOAM at np 1, 2, 4, 8 and 16 on 2× Xeon Silver 4410T, shared with another user's service. Pre-registered with addenda 1–4 (accept and filter: an unclean point is re-timed at most twice, then FAILED). **Card scope np 1–16 by Aniruddh's decision (orch 01:42 UTC 16 Dec), taken after the registered headline x16 np 18 FAILED rule (b) for both codes, a disclosed deviation.** Scored 2026-12-16 against spec 559e65a1eaf3 (`scorecard-h6-v9keys-ofhyg-card-np1-16`) | 60×50×48 / 40×50×30 | **CLAIMABLE [NOT REPLICATED: 1 machine; quote as single-machine]** for the np 1–16 card. **The registered card (headline x16 np 18) is NOT CLAIMABLE** (addendum 1): package 0's own heat raised its throttle count in np-18 rounds, with no co-tenant involved. OF x4 np 16 is FAILED (rule b), kept in the card and disclosed. score.py's 13 thermal WARNs are per series; checked per point, the kept points are CLEAN on rule (b) except OF x4 np 16, and every kept spread is ≤ 3.72 %. Controls +0.75 % and +0.49 % | **x16, np 16, 9.38× (host6)**: single machine, scope chosen after the failure. Per size over np 1–16: stock 7.12 → 4.82 (ours' efficiency at np 16 is 0.26 against OF's 0.38), x4 8.36–8.54, x16 9.38–11.20 (efficiency at np 16: 0.50 ours, 0.53 OF) | `h6-scaling/table-card.txt` (with Δt, cost, efficiency, predictions); `scorecard-h6-v9keys-ofhyg-card-np1-16/card.txt` §3 | PASS / PASS / PASS / PASS (a063's gates) |

**Scorecard v2 per point** (CLAIMABLE, single machine d1; `scorecard-v2-o014/card.txt` §3). Ours at $\Delta t$ 0.174 (mean CFL-limited step of the
accuracy run), pimpleFoam at 0.2:

| size (speedup vs stock tutorial OpenFOAM) | np 1 | np 2 | np 4 |
|---|---|---|---|
| stock | 0.66× | 0.71× | 0.81× |
| x4 | 0.73× | 0.85× | 0.97× |
| x16 | 0.85× | 1.05× | **1.26×** |

**Scorecard v3 per point** (CLAIMABLE, single machine d1; `scorecard-v3-a014/card.txt` §3). Multigrid FP64 at the ADR-0009 operating point,
main b02603a as pre-registered (timing `a021-v3perf-lab-12900k`), ours at $\Delta t$ 0.172, pimpleFoam as v2:

| size (speedup vs stock tutorial OpenFOAM) | np 1 | np 2 | np 4 |
|---|---|---|---|
| stock | 0.63× | 0.60× | 0.54× |
| x4 | 0.71× | 0.78× | 0.71× |
| x16 | 0.81× | 0.93× | **0.96×** |

- **Why v3 is below v2 on one desktop:** the FP64 multigrid is DRAM-bound out of cache. At x16 np 4 its `poisson_solve` is 441.6 ms/step,
  against FFT's ~248 ($F$ 1.77; `a016-x16-mixed-lab-12900k-4`). That one factor accounts for 1.26× → 0.96×. Multigrid was chosen for the
  projection at $10^3$–$10^6$ ranks (no all-to-all), not for one node.
- **Stock np 4** runs on 4x1x1 ($x$ rows of 15 cells, span 1.09): the sizing rule at desktop scale. At np 8 only 4x1x2 is valid (span 1.55).
  Multigrid needs its block sizes chosen with the mesh. The pre-registered configuration was not changed.
- **Measured after v3's build, not in that card:** A-023 (solve −4.9 % at np 5), A-005 (`momentum` −43 to −48 %), A-024 (FP32
  multigrid cycles: x16 np 4 solve −38 %). All three are in scorecard v4.

**Scorecard v4 per point** (CLAIMABLE, replicated on 2 identical machines of the same model; `scorecard-v4-a025/card.txt` §3).
- **What it runs:** the multigrid at the ADR-0009 operating point (2 fixed V(2,1) cycles) in mixed precision (amendment 2, the
  default since #92), with A-005's vectorised `rhs`. That includes A-023.
- **Build:** main 665ced3, whose `solvers/` tree equals the pre-registered candidate a43b709 (orch verified).
- **Timing records:** `a025-v4perf-lab-12900k` (d1) and `a025-v4perf-lab-12900k-4` (lab-4).
- **pimpleFoam:** v2's d1 series; lab-4's own `perf-of-*-aniruddh-lab-12900k-4` (within 4 % of d1).
- **Time steps:** ours at $\Delta t$ 0.1748 (the accuracy run's mean), pimpleFoam at 0.2.

| size (speedup vs stock tutorial OpenFOAM) | np 1 | np 2 | np 4 | np 1 / 2 / 4, lab-4 |
|---|---|---|---|---|
| stock | 0.90× | 0.82× | 0.72× | 0.90 / 0.81 / 0.73× |
| x4 | 1.04× | 1.12× | 0.97× | 1.03 / 1.11 / 0.99× |
| x16 | 1.22× | 1.42× | **1.43×** | 1.17 / 1.42 / **1.43×** |

- **v3 → v4 at the headline point:** ours went from 866.4 to 587.3 ms/step on d1 (−32 %). pimpleFoam, the meshes, the windows and the
  gates are unchanged. The two levers were measured separately:
  - A-024: solve −38 % at x16 np 4 (`a016-x16-mixed-lab-12900k-4`);
  - A-005: `momentum` −48 % at stock np 1 (`a005-rhs-split-lab-12900k-4`).

  Their split of the step is not separated in the card.
- **v4 is above v2's FFT card (1.26×)** at the headline point, now with the asymptotic route (no all-to-all). On one node there is no
  longer a trade between node speed and scaling class.
- **Stock np 4 is still below 1×** (0.72–0.73×). It is the 4x1x1 layout with 15-cell $x$ rows, as in v3. A block-shape test is approved
  next.
- **Not in the card:** A-026 (PR #94, §2) and A-028's grid chooser (PR #98). Both are in scorecard v5 (next).

**Scorecard v5 per point** (CLAIMABLE, replicated on 2 identical machines of the same model; `scorecard-v5-a029/card.txt` §3). Pre-registered
in A-029 and approved by orch (03:18 UTC).
- **What changed from v4:** the build is main 4a55a18 (`solvers/` = b428d5a), which adds A-026 and A-028. `run.dims auto` is given the
  node's α/β as machine config (`run.grid_alpha_s` 5e-7, `run.grid_beta_s_per_byte` 4.7e-10 = 8 ranks / half of 33.8 GB/s triad,
  `t008-triad-lab-12900k`). The picks do not change for β from 4e-11 to 1e-9 or α from 0.5 to 2 µs.
- **Grids (v4 → v5):** np 4: stock and x4 4x1x1 → 2x1x2, x16 2x1x2 (same). np 2: x4 2x1x1 → 1x1x2, others the same. np 1: 1x1x1.
- **Gates:** v4's records, reused because step 0 showed the same grids and bitwise-identical `restart.bin` on each gate's configuration
  and machine (`a029-v5-step0-lab-12900k`). The card's §1–§2 are byte-identical to v4's.
- **Timing records:** `a029-v5perf-lab-12900k` (d1) and `a029-v5perf-lab-12900k-4` (lab-4).
- **pimpleFoam:** v4's series on each machine. A pre-registered control re-timed x16 np 4 (3 runs before ours' series, 3 after; bar
  ±3 %): d1 −0.33 %, lab-4 −0.14 %, so both series stand.

| size (speedup vs stock tutorial OpenFOAM) | np 1 | np 2 | np 4 | np 1 / 2 / 4, lab-4 |
|---|---|---|---|---|
| stock | 0.92× | 0.83× | 0.75× | 0.91 / 0.83 / 0.76× |
| x4 | 1.06× | 1.12× | 1.12× | 1.06 / 1.12 / 1.14× |
| x16 | 1.25× | 1.47× | **1.51×** | 1.21 / 1.46 / **1.54×** |

- **Which change moved what** (ours' time per step, v5 / v4; the record's notes have the full table):
  - **x16 np 4 is A-026 alone** (same grid): −5.1 % on d1 (587.3 → 557.1 ms; predicted −5 %, A-026's A/B −5.3 %), with the solve
    −10.7 % and the other kernels unchanged. On lab-4 it is −7.2 %. The extra 2 points are on v4's side: there, lab-4's solve was 4 %
    slower than d1's, at v4's widest spread (4.1 %). In v5 the two solves agree.
  - **x4 np 4:** the grid gives −10 % of the step (A-027's same-binary pair: halo ×0.34, solve ×1.04) and A-026 −3.3 to −3.6 %.
    Together: 0.97–0.99× → 1.12–1.14×. v4's dip at x4 np 4 is gone.
  - **stock np 4:** the grid gives −3 %. A-026's share is inside the 1.4–1.6 % spread, which fits A-026 being smallest in cache.
  - **x4 np 2:** −0.4 / −0.7 %. A-028 picks 1x1x2 there, the one wrong winner among its 7 fitted pairs, which costs about 1.7 %.
  - **np 1 and the other unchanged-grid points:** −0.8 to −3.2 %, A-026 (its A/B: x16 np 1 −2.2 %).
- **Stock stays below 1×** at every np (0.75–0.92×). x4 and x16 are above 1× at every np on both machines.

**Scorecard v6 per point** (CLAIMABLE, replicated on 2 identical machines of the same model; `scorecard-v6-a033/card.txt` §3). Pre-registered
in A-033 and approved by orch (05:29 UTC). The timed build is the exact 4ce3d82 from `a033.bundle` (orch, 06:15 UTC).
- **What changed from v5:** three bitwise-identical byte cuts: A-030 (smoother sweep pair in one pass), A-031 (residual restricted row by
  row) and A-032 (projection in fewer passes). The keys, grids and harness are v5's. A-034 (WALE under omp simd) is left out by the
  inclusion rule, because it changes results at rounding level.
- **Gates:** v4's records, reused because step 0 showed the same grids and bitwise-identical `restart.bin` (v5 against v6) on each gate's
  configuration and machine (`a033-v6-step0-lab-12900k`). The card's §1–§2b are byte-identical to v5's.
- **Timing records:** `a033-v6perf-lab-12900k` (d1 job 336) and `a033-v6perf-lab-12900k-4` (lab-4 job 185). The grids are v5's.
- **pimpleFoam:** v5's series on each machine. The pre-registered control (x16 np 4, 3 + 3 runs, bar ±3 %) gave d1 −0.33 % and lab-4
  +0.22 %, so both series stand.

| size (speedup vs stock tutorial OpenFOAM) | np 1 | np 2 | np 4 | np 1 / 2 / 4, lab-4 |
|---|---|---|---|---|
| stock | 0.95× | 0.88× | 0.78× | 0.95 / 0.87 / 0.79× |
| x4 | 1.10× | 1.17× | 1.18× | 1.09 / 1.16 / 1.20× |
| x16 | 1.32× | 1.61× | **1.72×** | 1.27 / 1.61 / **1.76×** |

- **Predicted against measured** (ours' time per step, v6 / v5; the prediction multiplies the three changes' lab-4 component ratios):

  | point | predicted | d1 | lab-4 |
  |---|---|---|---|
  | x16 np 4 | 0.877 | 0.880 | 0.874 |
  | x16 np 1 | 0.947 | 0.948 | 0.952 |
  | x4 np 4 | 0.949 | 0.947 | 0.948 |
  | stock np 4 | 0.960 | 0.958 | 0.965 |

  - All within ±2 % on both machines.
  - The unmeasured points: x16 np 2 0.909 on both machines; stock np 2 0.945–0.946 (expected about 0.96–0.97); the rest 0.95–0.97.
  - The three cuts compose multiplicatively, as their same-binary A/B pairs said.
- **Stock stays below 1×** at np 2 and 4 (0.78–0.88×). The cuts help it least, because it is the smallest per rank.

**Scorecard v7 per point** (CLAIMABLE, replicated on 2 identical machines of the same model; `scorecard-v7-a036/card.txt` §3). Pre-registered
in A-036 (draft 1, approved by orch 09:11 UTC). **Not comparable to v2–v6 by a code change alone: the mesh changed.**
- **What changed from v6:**
  - **The mesh.** Ours now runs on 40×50×48 boxes instead of 60×76×90, i.e. 1.60× pimpleFoam's cells per box instead of 6.84× (O-019,
    A-036, §5). The spec change is `codes.ours.geometry.box_cells` only (PR #120, spec `sha256:00b403d0ac76`). No gate or threshold changed.
  - **The code.** v6's build plus A-034 (WALE under omp simd) and the face-statistics output (#111). The keys are v6's.
  - **The steps per run.** `OURS_STEPS` keeps v6's cell-steps per run (PR #121).
- **Gates, all rerun:**
  - They use the confirmation realisation (`a036-c1-confirmation-noise029`; run.noise 0.29, one draw), not the selection run.
  - The statistic is the face statistic (#111), Aniruddh's decision after O-019, fixed before any A-036 run. v2–v6 used the centre
    statistic and stay as published.
  - Accuracy, hold-out ($\mathrm{Re}_\tau$ 629.4) and refinement (60×76×72) all pass. The binding B.1 quantity is $w'^+$, 0.106 against
    0.145.
  - The selection realisation also passes every gate (table in `cell-ratio.md` and in the card's notes).
  - **Refinement, over five realisations:** passes B.3b in 4 of 5 independent realisations (R1, R2, R4, R5 pass; R3 fails; R4–R5 were
    run after R3's result); urms+ worsens under refinement in all five, by +0.011 pooled (+0.002 to +0.016; face statistic), which exceeds
    the between-realisation noise of the mean (2σ ≈ 0.006); records `a042-fused-reductions-gates` (R3), `c1-r4-r5-realisations` (R4, R5).
    R1 is the selection run (`a036-cell-ratio-candidates-lab-12900k-2`), R2 the confirmation run, R3 the A-042 gate run (a rounding-level
    change, so an independent realisation of the same scheme), R4 and R5 runs of R2's recipe on main d5b3e50 with `run.noise` 0.31 / 0.28
    (accuracy only). R3 fails B.3b(a) on $u'^+$: face +0.0148 > $k\sigma_\text{comb}$ 0.0121 (centre +0.0258 > 0.0128); its B.1 and
    hold-out pass. Face $u'^+$ change / $k\sigma_\text{comb}$: R1 +0.0162 / 0.0166 (pass by 0.0004), R2 +0.0128 / 0.0522, R3 +0.0148 / 0.0121,
    R4 +0.0077 / 0.0116, R5 +0.0018 / 0.0136; pooled +0.0107, sd 0.0059, se 0.0026 (n = 5). The centre statistic passes in 1 of 5 (R2).
    The verdict follows each run's half-window $\sigma$. Under the spec's estimator v7 stays
    CLAIMABLE (pre-registered on R2, and R1 passes); the refined $u'^+$ is 0.0668 on the v7 card (R2; $\varepsilon + k\sigma$ 0.0893) and 0.0749 in R1 (`a036-cell-ratio-candidates-lab-12900k-2`, C1-face),
    against the bar 0.189, so B.1 and B.3b(b) are unaffected. (This line said 0.075 without naming R1; corrected 2026-12-13.)
    The worsening itself is real (it exceeds the noise of the mean); O-020 tests a finer scorecard mesh against it (diagnostic only).
    Which mesh is the headline was Aniruddh's decision (orch, 2026-12-13 ~14:45 UTC). On 2026-12-14 he chose v8 (D1), then at ~10:50 UTC v9 (D1 + levers), §0.
- **Timing records:**
  - d1: `a036-v7perf-lab-12900k` (job 339). Its stock size comes from the ONE pre-approved re-time,
    `a036-v7-retime-d1-lab-12900k` (job 340).
  - lab-4: `a036-v7perf-lab-12900k-4` (job 188).
  - pimpleFoam: v6's series. The controls gave −0.25 % and −0.41 % on d1 and +0.19 % on lab-4, so the series stand.

| size (speedup vs stock tutorial OpenFOAM) | np 1 | np 2 | np 4 | np 1 / 2 / 4, lab-4 |
|---|---|---|---|---|
| stock | 7.09× | 7.53× | 8.11× | 7.04 / 7.47 / 8.58× |
| x4 | 8.55× | 10.74× | 12.27× | 8.52 / 10.73 / 13.09× |
| x16 | 10.18× | 13.18× | **15.39×** | 9.76 / 13.20 / **15.93×** |

- **Where v7's x16 np 4 number comes from** (measured; $c$ = time per step / cells):
  $$S = \frac{c_\mathrm{OF}}{c_\mathrm{ours}} \cdot \frac{N_\mathrm{OF}}{N_\mathrm{ours}} \cdot \frac{\Delta t_\mathrm{ours}}{\Delta t_\mathrm{OF}}
  = \frac{1003\ \mathrm{ns}}{57.8\ \mathrm{ns}} \cdot \frac{1}{1.60} \cdot \frac{0.2839}{0.2} = 17.4 \times 0.625 \times 1.420 = 15.39\ \text{(d1)}$$
  - lab-4: 997 / 55.5 = 18.0, then × 0.625 × 1.420 = 15.93.
  - v6 (d1, x16 np 4): 1.72× = (1003 / 74.6 ns) × (1 / 6.84) × (0.1748 / 0.2).
  - **The jump from v6 is ×8.95, in three factors:**
    - the cell ratio, 6.84 → 1.60: ×4.28;
    - the time step: the coarser mesh allows a larger CFL-limited step, $\Delta t$ 0.1748 → 0.2839 (×1.62);
    - ours' cost per cell-step, 74.6 → 57.8 ns: ×1.29.

    The product is 8.95, which matches 15.39 / 1.72.
- **Predicted against measured:**
  - v7's pre-registered x16 np 4 speedup was 11.9× (d1) / 12.2× (lab-4); the measured one is 15.39× / 15.93×. At x16 np 4, ours ran 23–24 %
    faster than predicted, outside the ±10 % band: **reported as a miss.**
  - Kernel timers (`scorecard-v7-a036/kernel_split.md`): about three quarters of the gap is the pressure solve (168 → 117 core-ns per
    cell-step, mostly from the smaller $N_y$ and shorter rows; the 1x1x4 grid pick is worth about 3–7 %).
  - About a fifth is SGS: A-034 is in v7's build, but its pre-registered effect was left out of the prediction.
- **Disclosures** (in the card's notes):
  - **d1's throttling:** r0's failure was d1 package throttling (97 °C, 3.9 GHz). The re-time had a one-time ≤ 50 °C cool-down,
    decided before it ran.
  - **Fairness:** d1's pimpleFoam stock series had no cool-down, so d1's stock speedups may carry a small favourable bias. The x16
    headline is unaffected.
  - **Short runs:** the stock runs last about 9 s.
  - **Scope:** np ≤ 4 on two desktops.
  - **At scale (v9, §4; PROJECTED, network ASSUMED (O-002 open); vs stock tutorial OpenFOAM):**
    - strong 12.5× at $10^3$ ranks, falling to about 4.4–4.8× at $10^5$–$10^6$;
    - weak 10.7×, flat;
    - compute-only 15.3×. The rest of the gap to the measured 15.4× is the assumed network;
    - at the 2.0 latency-exposure stress, strong is 3.15× at $10^6$.
  - **At scale on main d5b3e50 (v10, §4; PROJECTED, network ASSUMED; orch accepted 2026-12-13 15:43 UTC; vs stock tutorial OpenFOAM):** strong 12.7× at $10^3$,
    4.7× / 5.2× at $10^5$ / $10^6$; weak 11.0×, flat; compute-only 15.1×. The gain over v9 is only A-039 stage 1; **A-038 (node
    placement) is not credited**, because the model has no on-node fraction that applies to both codes.
  - **At scale, v11 (A-055, §4; `o017-layout-projection-v11`; PROJECTED, network ASSUMED, node size ASSUMED; on v7's mesh and
    calibration; vs stock tutorial OpenFOAM; orch accepted 2026-12-14 05:09 UTC):** strong 13.0× at $10^3$, 5.4× / 6.2× at $10^5$ /
    $10^6$; weak 11.6×, flat; Decision B PASS (strong $R(10^6)/R(10^5)$ 1.15). v10's model with the external review's three multigrid
    fixes: ours' multigrid traffic from the solver's real hierarchy, its collectives counted once, and Decision B on the injection network
    only. **The ITEM 3 caveat is closed:** A-054 (merged, #168) restores FP64-level convergence on the probe's $10^5$ / $10^6$ rows
    (1.000× FP64's residual, `a054v2-check-d1`), and v11 charges its FP64 levels. The A-055 desk-audit bracket (strong 4.61–7.08× at
    $10^6$) contained v11's value. v9 and v10 above stay as they were computed.

    v8c's ratios (§4) were calibrated on the old 60×76×90 mesh and do not describe v7.

Notes on the scorecards:
- **Replication gate.** `min_machines` 2 → 1 for Phase 1, labelled NOT REPLICATED (Aniruddh's decision; ADR-0007 C.6 amendment, PR #45,
  08:31 UTC), set before any 60×76×90 timing existed. It is the reason v2 can say CLAIMABLE on one machine.
- **Stock points.** They come from one final re-time after PR #49 (runs of at least ~10 s at np 4). The two earlier pimpleFoam attempts failed
  the 5 % spread gate at np 4 (8.3 % and 7.7 %; `perf-of-stock-attempt1-aniruddh-lab-1290`, `perf-of-stock-attempt2-aniruddh-lab-1290`).
- **Why the margin is narrow** (derived from v2's §3, not a speedup): per cell and step, ours costs 0.25 µs against 1.67 µs at x16 on np 1
  (6.7×), and 9.9× less at np 4. But 60×76×90 has 6.84× pimpleFoam's cells per box, and our step is 1.15× smaller (0.174 against 0.2).
- **Limitation, now answered:** B.3b was applied to ours only. A-011 has since run it on pimpleFoam, which passes (§5).
- **B.3b: decided, unchanged** (decision A, Aniruddh via orch, 2026-12-13 04:09 UTC). The full check, parts (a) and (b), stays. The draft
  redefinition (keep only part (b); logs 12:45 and 16:22 UTC 12 Dec) is withdrawn and no B.3b PR will be opened. The reason: pimpleFoam
  passes the full check on both pairs (A-011, §5) and ours does not on 40×50×60, so dropping (a) after seeing that would move the
  goalposts. v4 and v5 are claimable without it. Follow-up after the report, in the ensemble-σ ADR: part (a)'s test uses the half-window
  σ, which underestimates $U^+$'s run-to-run spread by about 2× (§5). Once the ensemble σ is adopted, 40×50×60 → 60×76×90 is re-tested
  for both codes under the same rule. If ours then passes, 40×50×60 can become a scorecard mesh through a pre-registered card, with no
  spec change.
- **Scorecard v3 (A-014), done** (`scorecard-v3-a014`, table above). It uses multigrid throughout (ADR-0009 step 3, 2 fixed V(2,1) cycles). That supersedes the FFT
  replication series of 14:40 UTC, so its numbers are dropped. Its gates:
  - accuracy on 60×76×90: every $\varepsilon$ within $0.62\,\sigma_\text{comb}$ of v2's FFT run, $\mathrm{Re}_\tau$ 400.4 (`a014-v3-acc-60x76x90-lab-12900k-2`);
  - refinement against 90×114×135: B.3b (a) and (b) PASS, and every error falls (`a014-v3-ref2-90x114x135-lab-12900k-2`);
  - hold-out at $\mathrm{Re}_\tau$ 590: every quantity far inside its bar (the largest, $u'^+$, at 0.101 of 0.189), $\mathrm{Re}_\tau$ 618.2 against v2's 616.5
    (`a014-v3-h590-90x114x135-lab-12900k`).
  Timing: d1 job 325 on main b02603a (`a021-v3perf-lab-12900k`); context: #78's code on d1, `a019-v3perf-lab-12900k`.
- **Scorecard v4 (A-025), done** (`scorecard-v4-a025`, table above). Pre-registered with orch: the same meshes, windows and restarts as
  v3; timing on d1 with lab-4 as the cross-check. Its gates:
  - accuracy on 60×76×90: every $\varepsilon$ within $1.7\,\sigma_\text{comb}$ of v3, and the largest moves are toward the DNS.
    $\mathrm{Re}_\tau$ 399.0; every $\varepsilon + k\sigma$ at most 0.51 of its bar (`a025-v4-acc-60x76x90-lab-12900k-2`);
  - refinement against 90×114×135: PASS, every error falls (`a025-v4-ref2-90x114x135-lab-12900k-2`);
  - hold-out at $\mathrm{Re}_\tau$ 590: at most 0.64 of the bar ($u'^+$). $\mathrm{Re}_\tau$ 614.6 (v3 618.2). $U^+$ moves
    $3.3\,\sigma_\text{comb}$ from v3 toward the DNS and $u'^+$ 2.3 away from it, with v2 between the two: the trajectory spread of §5
    (`a025-v4-h590-90x114x135-lab-12900k`).
  - divergence unchanged from v3.
- **Scorecard v5 (A-029), done** (`scorecard-v5-a029`, table above). The gates are v4's records, reused under the pre-registered
  identity check (`a029-v5-step0-lab-12900k`): the same grid and a bitwise-identical `restart.bin` (v4 a43b709 against v5) for the
  accuracy and refinement runs (lab-2) and the hold-out (d1). Timing: d1 job 334 and lab-4 job 179, each with the pimpleFoam control.
- **Scorecard v6 (A-033), done** (`scorecard-v6-a033`, table above). The gates are v4's records, reused under the same pre-registered
  identity check (`a033-v6-step0-lab-12900k`: v5 build-a029 against v6 build-a033). Timing: d1 job 336 and lab-4 job 185, each with the
  pimpleFoam control. Every pre-registered point is within ±2 % of its prediction.
- **Scorecard v7 (A-036), done** (`scorecard-v7-a036`, table above). It is the first card on the 40×50×48 mesh (cell ratio 1.60), with
  every gate rerun on an independent confirmation realisation. Refinement: passes B.3b in 4 of 5 independent realisations (R1, R2, R4,
  R5 pass; R3 fails; R4–R5 were run after R3's result); urms+ worsens under refinement in all five, by +0.011 pooled (+0.002 to +0.016;
  face statistic), which exceeds the between-realisation noise of the mean (2σ ≈ 0.006); records `a042-fused-reductions-gates` (R3),
  `c1-r4-r5-realisations` (R4, R5).
  r0 (`scorecard-v7-a036-r0`) failed one spread point under d1 throttling.
  One re-time of d1's stock size had its outcome rule fixed before it ran (orch, 11:22 / 11:44 UTC), and it passed. The prediction missed
  by 23–24 % on the fast side.
- **Scorecard v8 (O-020 D1 + A-049): the headline mesh since 2026-12-14** (Aniruddh). Its fair-timing score, `scorecard-v8-ofhyg`, was the headline card
  until ~10:50 UTC, when v9 on the same mesh replaced it (§0). This card (`scorecard-v8-candidate-d1-recip`, table above) is v8 vs stock tutorial timing: ours on 60×50×48 boxes
  (cell ratio 2.40) with `momentum.reciprocal` on, scored on spec #152 (box_cells only), which orch merges as the SPEC-CHANGE.
  - Gates on a fresh confirmation realisation (run.noise 0.34, key on): B.1, B.3b and the 590 hold-out pass; under refinement every error
    falls, $u'^+$ by −0.0189 (tol 0.0275), so v7's $u'^+$ cancellation is absent (O-020's three D1 selection runs: pooled −0.0036).
  - x16 np 4: 9.58× (d1) / 9.66× (lab-4) $= 20.1 / 20.3 \cdot \frac{1}{2.40} \cdot \frac{0.2287}{0.2}$. Cost per cell-step is 12–14 % lower than v7's,
    but the cell ratio (2.40 against 1.60) and Δt (0.2287 against 0.2839) give back more.
  - Pre-registered 10.68× / 11.05× (±10 %): **missed on the slow side**. A-049's step factor (0.777 at C1 np 4) does not hold at x16 np 4,
    where `momentum` is still 35 % of the step. A-046 step 1 (run record `a046-momentum-roofline`) explains it: with the key on, `momentum`
    at x16 np 4 costs 23.3 core-ns per cell-stage against an in-cache floor of 7.6–8.0, implying 84–96 % of lab-4's measured triad bandwidth.
    With the divisions gone, DRAM bandwidth bounds it there, so the key saves less (29.6 → 23.3 core-ns, −21 %, against −60 % at x16 np 1).
  - Three stock points first failed the 5 % spread rule (short ~5 s runs; d1 throttling). One stock re-time on both machines, with the
    rule fixed before it ran (orch, 17:52 / 17:58 UTC), passed; both series are registered.
  - **d1 thermal WARNs (disclosed next to the number):** the card has 3 thermal WARNs, all on d1's ours series, with the package throttle
    count rising inside each: stock (re-time) +7900, x4 +311, x16 +4357, **+12,568 events in total**. The state lines at each point's
    start and end show the package at 73–75 °C. The queue's 1-minute thermal log peaked at **93 °C** during the x4/x16 series (d1 job
    424) and **100 °C** during the stock re-time (job 431). Throttling slows ours, so it biases d1's speedups down, not up. lab-4 had no
    new events, and its 9.66× agrees with d1's 9.58× within 1 %.
  - Verified by orch (18:21 UTC). Aniruddh chose v8 on 2026-12-14 (~04:15 UTC, via orch), against fair-timing OpenFOAM (§0). The
    comparison he decided on (vs stock tutorial timing):

  | Aniruddh's choice | x16 np 4 (d1 / lab-4) | cell ratio | refinement (B.3b, face statistic) | record |
  |---|---|---|---|---|
  | **v7 / C1** (40×50×48), the headline until 2026-12-14 | 15.39× / 15.93× | 1.60 | passes in 4 of 5 realisations; $u'^+$ worsens in all five (+0.011 pooled) | `scorecard-v7-a036` |
  | **v8 candidate / D1 + reciprocals** (60×50×48, A-049 on) | 9.58× / 9.66× | 2.40 | clean on the 3 selection runs (3/3, pooled $u'^+$ −0.0036) and on the confirmation run ($u'^+$ −0.0189) | `scorecard-v8-candidate-d1-recip` |

## 2. Changes implemented (since the salvaged solver, 2026-12-11)
Salvaged v0: x-pencils, FFT in $x, z$ + tridiagonal in $y$, RK3 with a pressure solve per stage (12 all-to-alls per step), WALE, fixed $\Delta t$.

| id / PR | what it does | bound it attacks | measured effect: metric, before → after, machine, record | PROJECTED at $10^4$ ranks (record) | status: reason |
|---|---|---|---|---|---|
| A-001 / #2 | Symmetry-preserving convection on the graded $y$ mesh; bitwise restart | accuracy | Energy-error ratio under $\Delta t$ halving after the change: 7.99 (graded, 10.7) and 8.00 (uniform), i.e. only the time-integration error is left; d1, `a001-energy-ctest-lab-12900k`. (The old scheme's ratio from PR #2's description has no record, so it is not quoted.) $\mathrm{Re}_\tau$ 388.6 → 391.4, within run-to-run spread, laptop, `a001-old-scheme-dns` → `a001-new-scheme-dns` | n/a | adopted: energy-conserving as ADR-0006 requires; DNS change within noise |
| A-002 / #20 | FFTW plan flag and wisdom file as runtime config; benchmarks use `measure` | flops (FFT) | Component effect, `estimate` → `measure`: step ×0.94–1.00 (median ≈0.98), Poisson ×0.85–1.00; 0.06–1.92 M cells, np 1–4, laptop, `a002-g*-{estimate,measure}` | n/a | adopted for benchmarks: small gain; ctest keeps deterministic `estimate` |
| A-006 / #13 | Fixed $\Delta t$ 0.2 → 0.3 on 40×50×30, the largest accurate step | steps per simulated time | Component effect: steps per eddy turnover ÷1.5; all five $\varepsilon_q$ within $2\sigma$, $\mathrm{Re}_\tau$ 390.6 → 390.7, laptop, `a006-dt0-3` | n/a | superseded by A-007: adaptive step holds the same CFL |
| A-007 / #18 | CFL-adaptive $\Delta t$ (`time.cfl` 1.0, checked every step); time-weighted statistics | accuracy (step size transfers to other meshes) | Stock mesh: mean $\Delta t$ 0.295 vs fixed 0.3, statistics within $2\sigma$ (no speed change), laptop, `a007-cfl1-0`. CFL check 87 µs ≈ 1 % of a step, laptop, `a007-cfl-every-cost` | n/a (one 8-byte Allreduce per step, not projected) | adopted: same CFL on refined meshes and hold-outs, no sweeps |
| A-008, T-017 / #15, #21 | Scorecard mesh 40×50×30 → 40×50×60 (2× cells in $z$) | accuracy ($w'^+$) | $\varepsilon_{w'^+}$ 0.202 → 0.071 (bar 0.145: fail → pass); 2× cells, mean $\Delta t$ 0.295 → 0.271; laptop; `t017-stock-cfl10` → `t017-z2-w24` | n/a | superseded: fails B.3b(a) on $u'^+$ against 60×76×90 |
| O-014 / #42 (orch decision 07:30 UTC) | Scorecard mesh 40×50×60 → 60×76×90 per box | accuracy (gate B.3b) | Cost per turnover ×5.5–5.9 at x16, np 1–4, d1 (`crosscheck-x16-o014` → `scorecard-v2-o014`); ×5.3 by cells × $\Delta t$. B.3b: 40×50×60 fails vs 60×76×90 (`o009-ours-60x76x90-v1`); 60×76×90 passes vs 90×114×135 (`o014-ours-90x114x135`) | Cost ratio strong 2.01 → 0.44, weak 1.31 → 0.59 (40×50×60 row HYPOTHETICAL, 60×76×90 calibration; `o016-projection-asymptote`) | adopted: cheapest tested mesh passing B.3b |
| A-003 / #40, #44, #47 | `run.dims=auto`: process grid chosen at start-up by the comm model; `transpose` timer | messages, bytes (transposes); grid validity | One node: `auto` 0.3–8.3 % from the best grid, `mpi` 0.2–5.6 %, noise floor ≈5 %; d1; `a003-sweep-lab-12900k`. Scorecard series ran `mpi` | `MPI_Dims_create` grid invalid at $\ge 10^4$ ($p_y > N_y = 76$); 2.95–3.47× less modelled comm time at $10^3$–4096 (`a003-procgrid-projection`, PROJECTED, network ASSUMED). Best $p_y$ saves 42 % (strong) / 46 % (weak) of the step vs a naive valid grid (40×50×60, laptop calibration; `t019-projection`, `levers.txt`) | adopted (default `auto`): valid grid at target; neutral on one node |
| O-016 / #56, #58 | `time.pressure_stages=last`: one Poisson solve per RK3 step (Le & Moin 1991) | messages, bytes (all-to-alls); flops | All-to-alls per step 12 → 4, halo exchanges 10 → 6, laptop, `o016-mpicount-all` → `o016-mpicount-last`. Component effect: `poisson` ÷3, step ×0.67–0.78, lab-2, `o016-timers-*`. At matched accuracy (CFL 0.6 vs 1.0): cost per simulated time ×1.12–1.30 (slower), `o016-cfl-scan-m60x76x90` | At CFL 1 (inaccurate): strong 0.44 → 0.60 (`o016-projection-a2a-options`). At matched accuracy: strong 0.44 → 0.46, weak 0.59 → 0.60 (`o016-cfl-scan-m60x76x90`) | rejected as default (runtime option): CFL-1 splitting error; no gain at CFL 0.6 |
| A-012 / #60 | `poisson.solver=mg`: halo-only multigrid ($y$-line red-black smoother, $x, z$ semi-coarsening, exact coarsest solve), no all-to-all | messages (all-to-alls → halos); asymptotic class | Component effect: Poisson solve $F$ = MG / FFT time 0.79 (np 1), 0.85 (np 5) at tol $10^{-1}$ (1 V(2,1) cycle per solve); step 27.8 → 25.6 ms at np 5; all-to-alls per step 12 → 0; 60×76×90, lab-2, `a012-mg-round3-m60x76x90-lab-12900k-2`. Accuracy at tol $10^{-1}$: within $2\sigma_\text{comb}$ of FFT on all 5 quantities, ADR-0003 pass (so does a fixed single V(1,1) cycle), `a012-acc-m60x76x90-lab-12900k`; final build (one V(2,1) cycle per solve, ctest 12/12) confirmed, `a012-acc2-m60x76x90-lab-12900k`. Cycles per solve flat from 40×50×60 to 240×76×360, `a012-mg-trend-lab-12900k-2` | weak 0.59 → 1.37 (flat to $10^6$), strong 0.44 → 1.13 (`o017-layout-projection-v3`) | merged as an option (default `fft`), 2026-12-12; **confirmed** by orch (acc2 plus the divergence series): the O-017 route (ADR-0009, accepted). Divergence at one cycle per solve: end-of-step $\max|\nabla\cdot U| \approx 6\times10^{-3}\,U_b/\delta$ (median; largest $1.1\times10^{-2}$), rms $2.9\times10^{-4}$, bounded with no drift; FFT at round-off (`a012-div-m60x76x90-lab-12900k`). $x$–$z$ decomposition: A-013, #66 (merged). **Operating point amended to 2 fixed V(2,1) cycles per solve** (ADR-0009 amendment, #75): over 4 + 4 full-window runs, one cycle shifts $\mathrm{Re}_\tau$ by −1.1 and $\varepsilon_{\overline{uv}^+}$ by −0.0011 toward the DNS (Welch $t$ −4.1; `a012-spread-m60x76x90`). That is borrowed accuracy, as in O-016. Two cycles do not (3 + 4 runs, every $|t| < 2$; `a012-spread-t2-m60x76x90`). At 2 cycles $F$ is 1.32 (np 5), the divergence is 10× lower (median $\max|\nabla\cdot U|$ $6.5\times10^{-4}$), and the projection is weak 1.15–1.16 flat, strong 0.92–1.69 (`o017-layout-projection-v4`). Coarse-level agglomeration with the 1-rank hierarchy on every layout: A-015, #71 (factor 0.11–0.13 per cycle, `a015-agg-tests-lab-12900k-2`) |
| A-016 / #77 | FP32 V-cycles from the FP64 residual, FP64 update (`poisson.mg_precision=mixed`) | bytes (multigrid levels) | Component effect: $F$ 1.301 → 1.228 (−5.6 %), step −3.6 %, same residual and divergence; np 5, 60×76×90, lab-2, `a016-mixed-m60x76x90-lab-12900k-2` | n/a | merged as an option, not adopted: in-cache levels, little to gain from fewer bytes. **Out of cache it pays** (x16 240×76×360, lab-4, `a016-x16-mixed-lab-12900k-4`): `poisson_solve` 439.6 → 272.3 ms/step at np 4 (−38 %; $F$ 1.77 → 1.10 against FFT's 247.8), −25 % at np 1, step −20 % / −8 %; smoothing 2.4× faster: the FP64 solve is DRAM-bound there. Proposed as the default (A-024): first look passes (one mixed and one FP64 full-window run, both within $2\sigma_\text{comb}$ of the reference and ADR-0003 PASS, `a024-acc-pair-lab-12900k-4`); the 3-run spread test is running |
| A-019 / #78 | Span-aware `run.dims auto` for multigrid: `PoissonMG::spanRatio` (critical-path cells over the hierarchy) steers the process grid away from grids that agglomerate fine levels | load balance (ranks idle at agglomerated levels) | Component effect, `poisson_solve` at np 4, old → new grids: stock 28.4 → 21.4, x4 163.0 → 85.0, x16 566.7 → 447.3 ms/step. Old grids on d1 (`a019-v3oldgrids-lab-12900k`), new on lab-4 (`a019-v3perf-lab-12900k-4`): the same model, not the same machine; d1's own re-timing is queued | No change where runs are sized for the hierarchy (span ≤ 1.03); naive rank counts lose 10–20 % at $\ge 10^5$ (`o017-layout-projection-v5`) | adopted (merged 242875c) |
| A-020 / #81 | Per-kernel multigrid timers (`poisson.mg_timers`): ghosts, smooth, residual, restrict, prolong, coarse, other | diagnosis | Split of the solve at np 1 / np 5: smooth 41 / 31 %, prolong 24 / 17 %, restrict 12 / 12 %, residual 10 / 11 %, ghosts 6 / 19 %; timer overhead +3.6 % (kept off in timed runs); lab-2, `a020-mg-kernels-lab-12900k-2` | n/a | adopted as a diagnostic (merged 91b8c95); it pointed at the transfers (A-021) |
| A-021 / #82 | Vectorisable multigrid transfers: prolongation through a $z$-blended coarse row with a compile-time $x$ factor; restriction along the row | flops, bytes (scalar loops → SIMD) | Component effect: $F$ 1.32 → 0.99 (np 1), 1.30 → 1.09 (np 5); prolongation 5.3× and restriction 2× faster; step 97.9 vs FFT 98.5 ms (np 1), 28.0 vs 27.8 ms (np 5); residual after 2 cycles identical to 11 digits ($5.7961270500\times10^{-3}$; restriction keeps its summation order, prolongation rounds in a new order); 60×76×90, lab-2, `a021-mg-transfers-lab-12900k-2` | weak 1.13–1.16 → 1.19–1.22 (flat), strong at $10^4$ 0.92 → 0.96 (`o017-layout-projection-v6`; PROVISIONAL: in-cache $F$, see §4) | adopted (merged b02603a, orch's review) |
| A-022 / #85 | Multigrid span ratio reported on every grid; start-up warning above 1.10; sizing rule in the case README (each rank's $x$–$z$ block coarsens at least 3 times before agglomerating) | load balance (a guard, not a speed-up) | ctest 12/12; the warning fires on 1x1x2 and not on 2x1x1 (lab-2 job 326) | keeps v5/v6's sized-runs condition visible to users | adopted (merged 870ddee) |
| A-023 / #86 | Multigrid ghost exchange: both neighbours at once (Irecv/Isend/Waitall per axis), no exchange before the first smoothing of a zero-filled level, per-level ghost timers | messages (latency) | Component effect: $F$ 1.09 → 1.03 at np 5 (solve −4.9 %), step level with FFT (27.5 vs 27.7 ms); results identical; 60×76×90, lab-2, `a023-mg-ghosts-lab-12900k-2` | v7 is measured on 228e534, so it includes A-023 (§4) | adopted (merged 228e534); after scorecard v3, which stays on b02603a as pre-registered |
| A-005 / #90 | `Channel::rhs` per $(j,k)$ row: `__restrict` row pointers, three `#pragma omp simd` loops (u, v, w); in its own file, compiled with `-fno-tree-pre` under GCC only (GCC's PRE blocks the third loop); `-fopenmp-simd` instead of linking OpenMP | flops (scalar → SIMD; the kernel is compute-bound: same ns per cell at stock and x4) | Component effect, `momentum` ms/step: 52.47 → 27.30 (**−48.0 %**) stock np 1, 12.28 → 6.99 (−43.1 %) stock np 5, 212.10 → 111.52 (−47.4 %) x4 np 1; step −25.5 / −18.9 / −24.3 %; `sgs` unchanged; `restart.bin` after 100 steps IDENTICAL to main; lab-4, `a005-rhs-split-lab-12900k-4`. With GCC's PRE on, 2 of 3 loops vectorise: `momentum` −32 % (`a005-rhs-simd-lab-12900k-2`) | v8 recalibrates ours on the A-005 build: direct, mixed, weak 1.35–1.36 flat (`o017-layout-projection-v8`, §4) | adopted (merged 5c439b5); in scorecard v4 |
| A-024 / #89 | `poisson.mg_precision=mixed` as the multigrid default (ADR-0009 amendment 2) | bytes (out-of-cache multigrid levels) | Cost: as A-016 at x16 (`poisson_solve` −38 % at np 4). Accuracy, A-012's shift test: 3 full-window mixed runs (np 5, 2, 1; different trajectories) against the 4 FFT runs, every $|t| < 2$, largest 0.51 ($w'^+$); all pass ADR-0003; median end-of-step $\max|\nabla\cdot U|$ $6.4\times10^{-4}\,U_b/\delta$ (log column 8.5e-5, raw), unchanged from FP64 and from ADR-0009 amendment 1; lab-4, `a024-spread-mixed-lab-12900k-4`, `a024-acc-pair-lab-12900k-4` | strong 0.86 → 0.94; weak 1.03–1.07 → 1.20–1.23 (`o017-layout-projection-v7`) | accepted: ADR-0009 amendment 2 (#89, approved by orch 2026-12-13); default since #92 (merged 665ced3); in scorecard v4 |
| A-026 / #94 | Mixed multigrid outer loop: with a zero guess the first FP32 cycle's rhs is converted in the rhs copy loop, its correction is assigned instead of zero-fill + add, and at fixed cycles the last cycle's $\phi \mathrel{+}= e$ is folded into the final shift-and-copy | bytes (three fewer full-array FP64 passes per solve) | Component effect at x16 np 4: `poisson_solve` −10.9 %, step −5.3 % (575.9 → 545.5 ms); x16 np 1 −6.2 / −2.2 %; stock np 5 −3.6 / −2.1 %; `other` (solve outside the V-cycle) 4.55 → 2.75 s, the other kernels unchanged; `restart.bin` IDENTICAL on six paths; medians of 3, spreads ≤ 0.6 %; lab-2, `a026-mg-fuse-lab-12900k-2`. Basis: `other` was 26 % of the mixed solve (`a025-mg-kernels-x16-lab-12900k-4`) | not projected (lowers $c_\text{cell}$ by about the step change) | adopted (merged ad5fa66, orch's review); in scorecard v5: x16 np 4 −5.1 % (d1) / −7.2 % (lab-4) against v4, on the same grid |
| A-028 / #98 | `run.dims auto` picks the multigrid grid by modelled compute + halo: compute $c\,n\,((1-f)+f\,s)(1+r_0/n_x)$ (span $s$, $x$ rows $n_x$; $f$ 0.49, $r_0$ 8, all three config keys), halo from the α/β grid model (default: the target network; a node's α/β as machine config). It replaces the span filter that picked 4x1x1 at np 4 | layout (short $x$ rows, $x$-face halos, hierarchy span) | Component effect of the grid alone at np 4, same binary: x4 4x1x1 → 2x1x2 step −9.8 % (144.2 → 130.1 ms; halo ×0.34), stock −3.0 %; lab-4, `a027-blockshape-lab-12900k-4`. Model fit on 7 same-mesh pairs: rms 2.6 %, 6 of 7 winners right (x4 np 2 missed by 1.7 %), `a028-gridpairs-lab-12900k-4`. Fixed grids bitwise identical; `test_procgrid` pins the picks and a table on the strong and weak target meshes at $10^3$–$10^6$ ranks (span ≤ 1.10, long $x$ rows), `a028-checks-lab-12900k-2` | meets v8c's condition (sized blocks; §4) | adopted (merged b428d5a, orch's review); in scorecard v5: x4 np 4 0.97–0.99× → 1.12–1.14× together with A-026 |
| A-030 / #103 | Multigrid smoother: each red-black $y$-line sweep pair in one pass over the level (wavefront in $k$: colour A at plane $k$, colour B at plane $k-1$; colour-B lines that read ghosts after the same exchange), on levels with at least `poisson.mg_fuse_min_bytes` of $\phi$ + rhs per rank (default 4 MiB, a runtime key; ASSUMPTION for the target: one desktop's crossover) | bytes (fine-level smoother reads the level once per sweep pair instead of twice) | Component effect, same binary, key off → on, medians of 3, spreads ≤ 0.3 %: x16 np 4 step −5.5 % (545.0 → 515.2 ms), `poisson_solve` −12.3 %, `smooth` −29 % (6.31 → 4.50 s); x16 np 1 −1.2 %; x4 np 4 +0.3 % and stock np 4 +0.1 % (below the threshold: two passes, as before; within noise). Fused on every level, in cache was a loss (stock +1.6 %), hence the threshold. `restart.bin` IDENTICAL on 5 paths; lab-4, `a030-smooth-fused-lab-12900k-4` (first A/B) and `a031-residual-restrict-lab-12900k-4` (T1/T0, final) | not projected (lowers $c_\text{cell}$ at the weak block by about the step change; about 0 in cache, i.e. strong at $\ge 10^5$ ranks) | adopted (merged 700e5ec, orch's review); in scorecard v6 (with A-031 and A-032: x16 np 4 step 0.880 / 0.874 of v5, predicted 0.877) |
| A-031 / #104 | Multigrid residual restricted row by row: each fine $y$-row's residual goes into a row buffer and is restricted at once (`residualRestrict`), so the fine residual array is never stored or reloaded; levels that feed an agglomerated level keep two passes; key `poisson.mg_restrict_fused` | bytes (one write and one read of the fine residual per level per cycle) | Component effect, same binary, key off → on (with A-030 on), medians of 3, spreads ≤ 0.3 % (one stock repeat 1.7 %): x16 np 4 step −3.6 % (515.2 → 496.5 ms), `poisson_solve` −8.8 %, `residual` + `restrict` −31 % (3.71 → 2.56 s); x16 np 1 −2.0 %; x4 np 4 −2.0 %; stock np 4 −0.8 % (kernels unchanged). All pre-registered ranges met. With A-030 (both off → both on): x16 np 4 −8.9 % step, −20 % solve. `restart.bin` IDENTICAL on 6 comparisons; lab-4, `a031-residual-restrict-lab-12900k-4` | not projected (lowers $c_\text{cell}$ at the weak block; about 0 in cache) | adopted (merged #104, orch's review); in scorecard v6 (A-033) |
| A-032 / #107 | Projection in fewer passes over memory: with multigrid the divergence is computed row by row straight into the solver's rhs (`PoissonMG::solve(RowFn)`, no `div_` array), `p += phi` rides on the velocity-correction loop, and the flow-rate bulk is summed there in `bulk()`'s order (so `bulk()`'s pass goes); key `poisson.projection_fused` | bytes (three full-array FP64 passes per projection) | Component effect, same binary, key off → on, medians of 3, spreads ≤ 0.4 %: x16 np 4 step −3.7 % (544.65 → 524.29 ms), `poisson` −4.9 %; x16 np 1 −2.2 %; x4 np 4 −3.5 %; stock np 4 −3.3 %. Above the predicted range at three of four points (the bulk pass cost more than predicted, and the projection's arrays exceed the cache share at stock). `restart.bin` IDENTICAL on 7 paths; lab-4, `a032-projection-fused-lab-12900k-4` | not projected (lowers $c_\text{cell}$ by about the step change at every size: it is memory traffic even at stock) | adopted (merged #107, orch's review); in scorecard v6 (A-033; step 0 `a033-v6-step0-lab-12900k`: gate identity holds) |
| A-034 / #109 | WALE eddy viscosity by $(j,k)$ rows with the $i$ loop under `#pragma omp simd`, in its own file compiled with `-fno-math-errno` (so `std::sqrt` vectorises); key `sgs.wale_simd` | flops (a compute-bound kernel: 19 ns per cell per step, scalar) | Component effect, same binary, key off → on, medians of 3: `sgs` ×0.375; step x16 np 4 −3.8 %, x16 np 1 −6.7 %, x4 np 4 −3.8 %, stock np 4 −3.6 % (lab-4, `a034-wale-simd-lab-12900k-4`). **Not bitwise:** under GCC's default `-ffp-contract=fast` the vector loop fuses different multiply-adds than the scalar one (identical with `off`, lab-2 job 345); about $4\times10^{-16}$ after 12 steps. Checked against the accuracy gate instead (A-035, pre-registered): B.1 passes, max $\lvert\Delta\varepsilon\rvert/\sigma_\text{comb}$ = 1.00 against v4's acc run (`a035-wale-simd-acc-60x76x90-lab-12900k-2`) | not projected (lowers $c_\text{cell}$ by about the step change at every size) | adopted (merged #109, orch's review) as rounding-level; not in v6 (bitwise, gates reused); enters the next scorecard, which reruns all gates |
| A-039 / #137 | Multigrid stage 1: the coarse correction is interpolated into the fine ghost cells too (`poisson.mg_ghost_interp`, default on), so the first post-smoothing sweep skips its exchange; every interpolation written as `std::fma(w1, a, w2 * b)` so vector and scalar copies round alike | messages | Point-to-point messages per rank per step **−10.1 %**, halo bytes −9–10 %, collectives unchanged (x16 np 8, mpicount); **bitwise** vs exchanging and vs main (lab-2 job 370, native and generic builds) (`a039-stage1-ghost-interp`, `a039-pr137-vs-main-bitwise`) | §4 v10 (base) | adopted (merged #137): bitwise, fewer messages |
| A-038 / #139, #141 | Node-aware rank placement (`run.node_blocks`, default on): each node holds a compact block of the process grid, by `MPI_Comm_split` ordering before `MPI_Cart_create(reorder 0)`; #141 gathers node ids to rank 0 instead of all-gathering them | messages and bytes off-node | **Bitwise** (lab-4 369, lab-2 376b/376d incl. FFT); off-node neighbour messages per exchange 8 of 32 vs 16 of 32 on virtual nodes (measured counters); at 48 ranks per node (ASSUMED, O-002) 28 vs 98 of 192 by the solver's own count (`a038-node-blocks`, `a038-node-gather-followup`) | not projected: the model charges every halo byte to the network (an off-node fraction for both codes is future model work) | adopted (merged #139, #141): bitwise; the gain exists only on multi-node runs |
| A-042 / #140 | Fused reductions (`poisson.reductions_fused`, **opt-in**, default false): the flow-rate bulk is summed before the projection's correction and rides on the multigrid solve's last all-reduce | synchronisations | **Allreduce 7 → 4** per rank per step (x16 np 8, mpicount, lab-2 job 376); rounding-level (FP64 multigrid 2e-15 after 12 steps); default path bitwise main (job 382); multigrid restart exact with the key on, mixed precision (382d). Gates on a third C1 realisation: B.1 and hold-out PASS, **B.3b(a) FAIL on $u'^+$** (face +0.0148 > 0.0121), not attributable to A-042 (§1, v7 robustness) (`a042-fused-reductions-gates`) | §4 v10 (option row) | merged #140, opt-in: default-on waits for Aniruddh's decision on C1's B.3b robustness |
| A-041 / #142 | Multigrid stage 2: 2-deep ghosts on levels with even global $x$ and $z$ counts, one exchange per red-black pair (colour c smoothed in the first ghost ring too), rhs ring once per new rhs, 2-ring interpolation (`poisson.mg_ca_smooth`, **opt-in**) | messages | **Bitwise** (5 layouts, native and generic); x16 np 8: Isend **−30.8 %**, bytes **+9.5 %**; on one node **+1.4 % (np 4) / +2.2 % (np 8)** per step (lab-4 job 383, ABBA × 3, spread ≤ 0.4 ms) (`a041-ca-smooth-opt-in`) | §4 v10 (option row): −3.4 % weak; strong −0.8 to −2.7 % up to $10^5$, +4.7 % / +8.9 % at $3\cdot10^5$ / $10^6$ | merged opt-in (#142; orch 2026-12-13 15:43 UTC): pays only where latency dominates; post-merge default path bitwise (lab-2 job 388) |
| A-043 / #145 | Multigrid merge groups of at least 4 per direction (`poisson.mg_agg_group`, **opt-in**, default 2): the smallest group $g \ge$ the key that divides the rank count and keeps the merged block's cells divisible, so a 4x1x4 level merges onto one rank in one step instead of a 2x2 chain | messages and collective calls (coarse levels) | **Bitwise** (agg 4 vs 2 and vs main, 4 layouts); mpicount at np 16 (4x1x4): rank 0's Gather calls **12 → 6**, its Isends **−18 %** (x16) / **−26 %** (stock); multigrid span +1.4 % (x16) / +20 % (stock, tiny blocks); np 8: Gather mean −17 %, max unchanged; no timing (np 16 uses E-cores); lab-2 job 390 (`a043-agg-group-lab-12900k-2`) | not projected: the model's multigrid term has no per-level rank count | merged opt-in (#145; orch 2026-12-13 15:43 UTC): for a cluster evaluation (O-002); default stays 2 |
| A-049 / #151, #175 | Division-free momentum stencils (`momentum.reciprocal`; merged opt-in in #151, **main's default since #175** (33c18d0b, 14 Dec), key kept): `rhs` multiplies by reciprocals of $\Delta x$, $\Delta z$, $\Delta y_j$, $h_j$ computed once per row instead of 48 vector divisions per cell per stage | flops (division throughput) | Measured on C1 np 4, lab-4 (`a049-division-free-momentum`): `momentum` −64.7 %, step −22.3 % (pre-registered −50..−75 % / −18..−26 %). Rounding level: 2–7e-15 after 40 steps with FP64 multigrid/FFT; the FP32-correction multigrid amplifies it to ~1e-10. Its gates are the v8 candidate card's, run with the key on. | not projected | merged opt-in (orch approved 17:36 UTC); ON in v8 (the headline), not in v7. Aniruddh (14 Dec): it becomes the default as part of the headline, PR #175 (orch reviews; the key stays) |
| A-050 / #155 | Division-free projection and RK update (`projection.reciprocal`, **opt-in**, default false; default bitwise vs main): the divergence, the velocity correction and the RK update's pressure gradient multiply by per-row reciprocal coefficients instead of 10 divisions per cell per stage; main's loops stay in the `else` branches | flops (division throughput) | Measured on C1 np 4, lab-4, with A-049's key on (`a050-division-free-projection`): step −4.4 % over A-049 alone (pre-registered −4..−8 %; ranges separate), both keys −26.1 % vs the default; ctest 12/12; accuracy n = 3 by A-044's rule **SURVIVES** (largest shift $u'^+$ +0.0026 / 0.0037; B.1 3/3) | not projected | merged, **opt-in** (orch, 13 Dec); set on in the runs of `scorecard-v9-d1-levers-ofhyg-a2` (**CLAIMABLE**, 11.29× / 11.28×, with A-046 and A-051; together they give ~+21 % on lab-4 over v8, §0); **default since 2026-12-16** (Aniruddh's decision, A-071, #213; `=false` restores the path before, bitwise) |
| A-046 / #158 | FP32 RK tendencies (`momentum.tendency_fp32`, **opt-in**, default false; default bitwise vs main): $R^{new}$, $R^{old}$ stored in FP32, all arithmetic FP64 (one rounding at the store) | bytes (48 of `momentum`'s ~184 B per cell-stage; the kernel is DRAM-bound out of cache with A-049's key, `a046-momentum-roofline`) | lab-4, np 4, both reciprocal keys on, b f f b × 3 (`a046-fp32-rk-tendencies`): x16 step **−9.0 %** (112.62 → 102.47 ms), `momentum` −26.3 % (pre-registered −7..−9 % / −20..−26 %: the fast edge); C1 +1.1 % (in cache; ±3 % band). Accuracy n = 3 by A-044's rule **SURVIVES** (largest $v'^+$ −0.0042 / 0.0081; B.1 3/3) | not projected (applies where the momentum kernels run out of cache, as the target's weak-scaling blocks do) | merged, **opt-in** (#158, orch, 13 Dec); set on in the runs of `scorecard-v9-d1-levers-ofhyg-a2` (**CLAIMABLE**, with A-050 and A-051, §0); **default since 2026-12-16** (Aniruddh's decision, A-071, #213; `=false` restores the path before, bitwise) |
| A-051 / #160 | Fused RK stage (`momentum.fused_stage`, **opt-in**, default false; default bitwise vs main): `rhs` writes each $k$ plane into a 2-plane buffer and the RK update of plane $k-1$ follows at once, $R^{old}$ read and $R^{new}$ written in place (no $R^{new}$ array, no swap) | bytes (184 → 112 B per cell-stage FP64, 136 → 88 with FP32 tendencies) | lab-4, x16 np 4, both reciprocal keys on, 4 variants interleaved × 3 (`a051-fused-rk-stage`): FP64 step **−9.0 %**, `momentum` −27.9 %, `restart.bin` **bitwise** the unfused one; on FP32 tendencies step **−5.3 %**, `momentum` −20.9 %; both levers −13.9 % step. Pre-registered −10..−14 % / −7..−10 %: **missed on the slow side** (fused kernels at 80–82 % of triad vs 97 %). C1 +0.8 / +1.2 %. Accuracy n = 3 (fused + FP32) **SURVIVES** | not projected (out-of-cache blocks, as A-046) | merged (#160), **opt-in**; set on in the runs of `scorecard-v9-d1-levers-ofhyg-a2` (**CLAIMABLE**, with A-046 and A-050, §0); **default since 2026-12-16** (Aniruddh's decision, A-071, #213; `=false` restores the path before, bitwise) |
| A-053 / #165 | First multigrid cycle's correction kept in FP32 (`poisson.mg_e1_fp32`, **on by default** since #165, 13 Dec; key kept): in the mixed 2-cycle zero-guess solve the FP64 pass $\phi = 0 + e_1$ is dropped, and the cycle-2 residual and the final pass read $0 + e_1$ | bytes (20–28 B per level-0 cell per solve) | **Bitwise** (ctest 12/12; test_mg 3k on 9 decompositions, 1–8 ranks, largest difference 0; restart.bin IDENTICAL in 4 comparisons). lab-4 job 449, x16 np 4, all four v9 levers on, e o o e × 3: step **−3.25 %** (96.036 → 92.913 ms), solve −7.6 % (pre-registered −3..−7 % / −7..−16 %: inside, at the slow edge; ranges do not overlap); C1 −0.3 % (noise) (`a053-mg-e1-fp32`) | not projected separately (in v11 with A-054, §4) | adopted, default on (#165): main's default, so in every v9 run (no key set) |
| A-071 / #213 | v9's three levers default true: `projection.reciprocal` (A-050), `momentum.tendency_fp32` (A-046), `momentum.fused_stage` (A-051); each key stays | none (a default) | A run with the new defaults is bitwise main's old defaults plus the three keys (restart.bin, 60×50×48, np 1 and 4, host6 job 018); its speed and accuracy are the v9a2 card's (`scorecard-v9-d1-levers-ofhyg-a2`) and `a063-regate-v9keys-lab-12900k-4`'s; future cards need no keys | as v9 | adopted: Aniruddh's decision (16 Dec, via orch) |

## 3. Tried and rejected / dead ends
- **O-016 `last` at CFL 1:** $\varepsilon_{U^+}$ shift −0.021 (2σ_comb 0.008), $\mathrm{Re}_\tau$ 399.7 → 391.1. The shift shrinks ≈8× at CFL 0.5, so it is a
  time-splitting error, and its move towards the DNS was error cancellation (`o016-ab-m60x76x90`, `o016-cfl05-m60x76x90`).
- **O-016 `last` at its largest accurate CFL (≈0.6):** passes the A/B at 0.6, fails at 0.75 (4.4σ on $U^+$). Cost per simulated time ×1.12–1.30
  on lab-2; within ±12 % of `all` at $10^3$–$10^5$ (PROJECTED). No gain at matched accuracy (`o016-cfl-scan-m60x76x90`).
- **O-016 `last` at CFL 0.6 combined with multigrid** (orch's check, 2026-12-12). This is derived from the records named here, with no new
  run. Per unit of simulated time, `last` at CFL 0.6 against `all` at CFL 1, both with `mg`:
  - It breaks even at $F = 1 + (q - 0.6)/(0.8\,s) \approx 3.0$–$3.5$, where:
    - $q$ = `last`/`all` step time with FFT, 0.75–0.78 at np 1 (`o016-timers-*`);
    - $s$ = one FFT solve's share of an `all` step, 0.275/3 (`a012-mg-round3-m60x76x90-lab-12900k-2`).
  - With the measured $F$ = 0.85 it is 1.28–1.33× slower. It would pay only if the pressure solves were more than about 55 % of an `all`
    step. With `mg` they are about 24 % on the desktop, and the v3 projection keeps them compute-bound to $10^5$ ranks. Not a candidate.
- **Pressure guess `zero`:** four of five quantities outside 2σ_comb; $-\overline{u'v'}^+$ 0.015 → 0.065 (`o016-ab-m60x76x90`).
- **Pressure guess `extrapolated`:** unstable at production CFL. On 40×50×30 at $\Delta t$ 0.3 it is NaN from step 40 (stable at 0.15). On 60×76×90 at
  CFL 1 the CFL overshoots to 1.60 and the 50-step mean $\Delta t$ falls to 0.10–0.14, against 0.174 for `all` (`o016-extrap-stability`).
- **y-pencil layout (O-017):** with O-016+ & O-015, weak 1.63 / 1.51 / 1.09 at $10^3$ / $10^5$ / $10^6$, decaying ×0.72 (injection) and ×0.64
  (bisection) over the last decade; no valid strong grid at $10^6$: the same $N_y \min(N_x, N_z)$ cap (`o017-layout-projection-v2`, PROJECTED).
  It assumes O-016+, which is not adopted. The first projection (`o017-layout-projection`) used infeasible grids and is superseded.
- **40×50×60 scorecard mesh:** fails B.3b(a) on $u'^+$ (+0.0255 > 0.0208) against 60×76×90; scorecard v1 NOT CLAIMABLE (`o009-ours-60x76x90-v1`).
- **O-015 FP32 transposes (not built):** PROJECTED +21 % at $10^4$ (strong 0.44 → 0.54). It shifts the curve, not its slope
  (`o016-projection-a2a-options`, `o016-projection-asymptote`).
- **A-004 distributed PCR in $y$ (not built):** PROJECTED at most +20 % at $10^4$ (0.44 → 0.53, upper bound) (`o016-projection-a2a-options`).
- **All three cuts on 60×76×90:** PROJECTED minimum 0.61× over $10^3$–$10^5$; nothing reaches 1 (`o016-projection-requirement-ge1`).
- **Fixed $\Delta t$ 0.4 / 0.5 (A-006):** $\mathrm{Re}_\tau$ 390.6 → 386.5 / 383.4, $U^+$ outside $2\sigma$ (`a006-dt0-4`, `a006-dt0-5`).
- **CFL target 1.2 (A-007):** $\varepsilon_{U^+}$ 0.0231 vs 0.0289, outside $2\sigma$ through a lower $\mathrm{Re}_\tau$ (error cancellation) (`a007-cfl1-2`).
- **CFL check every 10 steps:** max CFL drifts 1.15 → 1.45 between checks at target 1.2 (`a007-cfl-every-cost`).
- **80×50×60 mesh (A-008):** passes the provisional bar, but ≈3× the cost of 40×50×60 (2× cells, ≈1.4× steps at $\Delta t$ 0.17);
  $\Delta t$ 0.3 was not converged (max CFL 2.1) (`a008-x2z2-dt017`, `a008-x2z2-dt03`).
- **OpenMP threads per rank:** 90×114×135 on d1: 8×1 89.3, 8×2 126.7, 4×2 125.7, 2×4 204.1 ms/step; pure MPI per core kept
  (`o014-openmp-layout-lab-12900k`: one run per layout, a sanity test).
- **Temporal blocking across RK stages:** rejected at scouting, no run: every stage ends in a global solve (card `temporal-blocking-across-rk-stages`).
- **Multigrid cycle shapes (A-017, config only):** no shape reaches the operating point's residual at a lower $F$. V(1,1)×2 has $F$ 1.14
  but 3.6× the residual; W(2,1)×1 has $F$ 1.41 and a residual no better than V(2,1)×1 (`a017-shapes-m60x76x90-lab-12900k-2`).
- **V(1,1)×2 against the statistics (A-052, config only, 13 Dec; `a052-mg-v11x2-probe`):** A-017's residual criterion is not the accuracy rule,
  so V(1,1)×2 was run through A-044's (3 realisations, all four opt-in keys on). Not shifted beyond tolerance (largest $u'^+$ +0.0025 / 0.0037;
  B.1 3/3), but the end-of-step divergence is ~5× larger. lab-4 np 4: x16 step −3.9 % (pre-registered −4..−8 %, a miss), C1 −13.2 %
  (−3..−7 %, a miss on the fast side); halo exchanges −30 %. A config option for Aniruddh; the operating point stays ADR-0009's.
- **Smoother layout with $y$ slowest (A-018, micro-benchmark):** one colour pass gains 0–13 % (the gate was 2×). The smoothing arithmetic
  was not what made $F > 1$; A-020's split found the transfers (`a018-smooth-layout-bench-lab-12900k`).
- **Warm-started pressure correction (A-040):** the same stage a step earlier as the multigrid guess leaves a median relative residual of
  0.547 (best-scaled 0.523) on a developed v7 field, against the 0.12 one cold V(2,1) cycle reaches; a pre-registered cut, so no
  solver change (`a040-step1-probe-rejected`; card `warm-start-pressure-correction`).
- **CFL 1.2 / 1.4 on the v7 mesh (A-044, desktop-lever probe P-1, pre-registered kill rule):** against the five CFL-1.0 realisations,
  CFL 1.2 shifts $\varepsilon_{U^+}$ by −0.0037 (tolerance 0.0033) and $\mathrm{Re}_\tau$ by −1.51 (1.50); CFL 1.4 shifts $U^+$, $v'^+$,
  $\overline{u'v'}^+$ and $\mathrm{Re}_\tau$ (−3.07). Both killed: the shifts grow with CFL, so $\Delta t$ is accuracy-limited on 40×50×48 too
  (`a044-p1-cfl-probe`).
- **Wall-modelled LES (A-047, a-priori, no solver change):** replacing the $y^+ < 30$ band of C1's profiles by a log-law wall model
  puts $u'^+$ 0.44, $w'^+$ 0.31 and $\overline{u'v'}^+$ 0.30 over their bars (0.189 / 0.145 / 0.082); that band carries 52–58 % of the
  $u'^+$ and $\overline{u'v'}^+$ error. Killed before any build (`a047-wm-apriori`).
- **Skip stage 2's projection (A-045, `time.pressure_stages=13`, built on a branch, not merged; pre-registered):** the step falls
  **−18.2 %** (4.659 → 3.810 ms, C1 np 4, lab-4, ABBA × 3; predicted −18 %), but against the five CFL-1.0 realisations $U^+$ shifts
  −0.0124 (tolerance 0.0033), $\overline{u'v'}^+$ −0.0023 (0.0013) and $\mathrm{Re}_\tau$ 400.8 → 395.6 (1.5), all three realisations
  clear of the ensemble. The splitting error is 0.6 of O-016 `last`'s (predicted 0.2); it moves towards the DNS by cancellation, so
  the rule is two-sided. At matched accuracy (CFL ≈ 0.66, derived) it would be ×1.24 slower (`a045-skip-stage-projection`).
- **Open, not built, no record:** A-010 lagged Iallreduce, O-010 FP32 solver. (A-005's fused RK-stage kernel was built as A-051, #160: §3 row
  `momentum.fused_stage`.)

## 4. At scale (PROJECTED, network ASSUMED; not measured; vs stock tutorial OpenFOAM)
> **Every projection below (v1–v8c) is calibrated on 60×76×90, the mesh of scorecards v2–v6.** None of them describes scorecard v7
> (40×50×48). v7's at-scale projections are v9 (`o017-layout-projection-v9`, v7's binary) and v10 (`o017-layout-projection-v10`, main
> d5b3e50 with A-039 stage 1; A-038 not credited).
>
> **v11 (A-055) is primary for v7's mesh;** v9 and v10 are kept as computed. v11 corrects the model's multigrid terms for ours (the
> external review's three items) and charges A-054's FP64 levels, which close ITEM 3 (at $p \gtrsim 10^5$ the mixed multigrid without
> A-054 would not converge: `item3-fp32-coarse-shift-probe`; with it, 1.000× FP64's residual, `a054v2-check-d1`). v9's and v10's
> points at $p \ge 10^5$ describe the solver before that fix.
>
> **v11b.1 (A-072) is primary for the headline** (D1 with v9's levers, vs fair-timing pimpleFoam); v11b is kept as published, and
> v11 and v11.1 stay as computed for v7's mesh. v11b is v11.1 with ours recalibrated on D1 blocks (lab-4 job 543, v9's levers on),
> ours' Δt 0.2298, D1's reference tilings and spans, and the multigrid structure constants refitted on host6's counts (#215 put them
> in the spec). v11b.1 is v11b with ours' multigrid bytes corrected in the model (#218), computed after v11b was verified (not
> pre-registered).
>
> Everything in this section is a model projection. Network (spec, ASSUMED): 2 µs per message, 3 µs per collective stage, 12.5 GB/s per node,
> 48 ranks per node. Calibration: d1 timings and the 16 `o014-comm-*-lab-12900k` records on 60×76×90 (latency exposure: pimpleFoam
> 0.99; ours' FFT 1.60 up to v8, ours' multigrid 1.137 from v8b on), unless stated. v8 recalibrates ours on lab-4 (`o017-v8-calib-lab-12900k-4`). Communication counts are complete (`o008-coverage-of`). Not modelled: overlap, GAMG coarse levels, contention.

| projection | record | cost ratio (pimpleFoam ÷ ours) | bound / note |
|---|---|---|---|
| T-019, first projection (laptop, 40×50×60) | `t019-projection` | efficiency at $10^5$, not a ratio: ours weak 0.57, strong 0.21; pimpleFoam 0.99, 0.74 | ours network-bandwidth-bound; superseded by the v2 calibration |
| **Scorecard v2, as built** | `scorecard-v2-o014` | strong 0.77 / 0.44 / 0.31; weak 0.70 / 0.59 / 0.45 at $10^3$ / $10^4$ / $10^5$ | ours bandwidth-bound from $10^4$ (strong), throughout (weak); pimpleFoam compute-bound |
| **Node bandwidth ×2** (25 GB/s, scratch spec) | `scorecard-v2-sens-bw2x` | strong 0.97 / 0.59 / 0.40; weak 0.90 / 0.79 / 0.63 | gap narrows, stays below 1 |
| As built, out to $10^6$ | `o016-projection-asymptote` | weak 0.28 at $10^6$; strong: no valid x-pencil grid at $10^6$ | falls monotonically with $p$ |
| O-016 at matched accuracy (`last`, CFL 0.6) | `o016-cfl-scan-m60x76x90` | strong 0.73 / 0.46 / 0.34; weak 0.71 / 0.60 / 0.47 | within ±12 % of as built |
| All three cuts (O-016+, O-015, A-004*) | `o016-projection-a2a-options` | strong 1.40 / 0.90 / 0.61; weak 1.39 / 1.18 / 0.88 | O-016+ parts ASSUMED; A-004* upper bound; O-016 since rejected |
| Break-even box mesh, O-016+ & O-015 | `o016-projection-requirement-ge1` | ≈48×60×72 (207k cells per box): minimum 1.10×; 60×76×90: 0.60× | HYPOTHETICAL meshes |
| **O-017 v2, multigrid** $F$ = 4 / 10, O-016+ & O-015 | `o017-layout-projection-v2` | weak 1.28 / 1.29 / 1.29 and 0.87 / 0.88 / 0.88 at $10^3$ / $10^5$ / $10^6$ | flat; $F$ ASSUMED (CaNS-EIGEN, claimed 4–14) |
| O-017 v2, break-even $F$ (weak, 60×76×90) | `o017-layout-projection-v2` | $F \lesssim 6.7$ with O-016+; $F \lesssim 1.9$ with three solves per step | O-016 not adopted, so the 1.9 threshold applies unless recomputed |
| O-017 v3, multigrid with A-012's measured inputs (superseded by v4: one cycle per solve shifts the statistics) ($F$ 0.85, 1 cycle per solve, 8 halo planes per cycle per level, three solves per step) | `o017-layout-projection-v3` | weak 1.37 / 1.38 / 1.38 at $10^3$ / $10^5$ / $10^6$ (flat); strong 1.37 / 1.13 / 1.39 / 2.75 at $10^3$ / $10^4$ / $10^5$ / $10^6$; with +1 cycle per decade of $p$: weak 1.37 → 1.13 | compute-bound; unchanged under the bisection-limited network; assumes an $x$-$z$ decomposition (A-013, #66) with coarse-level agglomeration (not built) |
| O-017 v4, multigrid at the amended operating point (superseded by v7: in-cache $F$; and by v8: optimistic by the layout effect) (2 fixed V(2,1) cycles per solve, $F$ 1.32; multigrid term as built: 1 reduction per solve, agglomeration, coarsest all-gather over ≤ 25 ranks; model #72) | `o017-layout-projection-v4` | weak 1.15 / 1.16 / 1.16 at $10^3$ / $10^5$ / $10^6$ (flat); strong 1.18 / 0.92 / 0.99 / 1.69 at $10^3$ / $10^4$ / $10^5$ / $10^6$ | compute-bound; the as-built terms move the ratios by ≤ 0.02, the second cycle accounts for the drop from v3; a lower $F$ (A-016, mixed precision) is the lever for strong scaling at $10^4$–$10^5$ |
| O-017 v5: v4 with the hierarchy's span ratio at the projected grids ($F_\text{eff} = F \times$ span; A-019 follow-up) | `o017-layout-projection-v5` | runs sized for the hierarchy (blocks of $2^a$ cells per side): as v4 within 0.02, so **v4 and v6 hold only under that sizing rule** (case README; the solver warns at start-up above span 1.10, A-022). Naive rank counts ($2^k \cdot 3$; span 2.0–3.2 at $\ge 10^5$): strong 0.87 / 1.17 / 1.56 at $10^5$ / $3\times10^5$ / $10^6$ (v4 0.99 / 1.27 / 1.69), weak 0.90 at $10^5$ (v4 1.16) | run-sizing rule: pick the mesh and rank count so the hierarchy divides; first-order span model |
| O-017 v6: v5 with A-021's $F$ 1.09 — superseded by v7 (and v8): $F$ from an in-cache size (82k cells per rank, stock np 5), but the weak problem holds 1.64 M cells per rank, where the FP64 $F$ is 1.77 (x16 np 4, `a016-x16-mixed-lab-12900k-4`), and strong holds 6.8 M / 684k / 68k / 6.8k at $10^3$–$10^6$; superseded by v7's size-dependent $F(n)$ (np 5; sized runs; naive rank counts as in v5: strong 0.91 / 1.20 / 1.59 at $10^5$ / $3\times10^5$ / $10^6$, weak 0.97 at $10^5$) | `o017-layout-projection-v6` | weak 1.19 / 1.22 / 1.22 at $10^3$ / $10^5$ / $10^6$ (flat); strong 1.24 / 0.96 / 1.01 / 1.70 at $10^3$ / $10^4$ / $10^5$ / $10^6$ | compute-bound to $3\times10^4$, where the gain is 5–6 % ($\approx \phi_\text{solve}\,\Delta F$); the strong dip at $10^4$–$3\times10^4$ is unchanged; $F$ is a one-desktop number (A-021 in review) |
| O-017 v7, FP64: v6 with a size-dependent $F(n)$ — **superseded by v8 direct**: optimistic by the layout effect, 10–40 % in ours' compute ($F$ measured at 82k–6.6 M cells per rank: 1.05 at 82k, np 5; 1.67 at 410k and 1.74 at 1.64 M, np 4, out of cache, so bandwidth-bound; picked per $p$ by the nearest $\log n$ among the np 4/5 points; d1, main 228e534) | `o017-layout-projection-v7` | weak **1.03 / 1.06 / 1.07** at $10^3$ / $10^5$ / $10^6$ (flat); strong 1.07 / 0.86 / 1.01 / 1.70 at $10^3$ / $10^4$ / $10^5$ / $10^6$. With the np 1 points instead (one busy core, no bandwidth sharing): weak 1.25–1.28 | still $\ge 1$ and flat in weak scaling, with a 3–7 % margin; $F$ depends on how many cores share the bus (410k: 0.99 at np 1, 1.67 at np 4), so a full cluster node may sit above the np 4 points; $c_\text{cell}$ is still v4's and does not include A-005 |
| O-017 v7, mixed (`poisson.mg_precision=mixed`; $F$ 0.92 / 1.17 / 1.06 at 82k / 410k / 1.64 M) — superseded by v8 direct, as v7 FP64 | `o017-layout-projection-v7` | weak **1.20 / 1.23 / 1.23** at $10^3$ / $10^5$ / $10^6$ (flat); strong 1.25 / 0.94 / 1.03 / 1.70. np 1 points: weak 1.30–1.33 | restores v6's margin; the basis of ADR-0009 amendment 2 (A-024, PR #89, proposed) |
| O-017 v8 direct, mixed (orch agreed 'direct' as primary 2026-12-13 01:26 UTC; **superseded by v8b**, which only replaces the latency exposure). Ours is calibrated on the multigrid runs themselves at np 4 (cost factor 1), on the A-005 build (main 665ced3's solvers tree), so $c_\text{cell}$ holds the solve and every layout effect. The weak problem's 1.64 M cells per rank is the x16 2x1x2 block, measured as is | `o017-layout-projection-v8` (calibration `o017-v8-calib-lab-12900k-4`) | weak 1.35–1.36 at $10^3$–$10^6$ (flat); strong 1.41 / 1.37 / 0.95 / 0.98 / 0.96 / 1.20 / 1.52 at $10^3$ / $3\cdot10^3$ / $10^4$ / $3\cdot10^4$ / $10^5$ / $3\cdot10^5$ / $10^6$ (with the FFT's exposure 1.596) | the F-based model (v4–v7) under-counts the multigrid layout's compute at np 4 by 10 % (x16 mixed) to 40 % (stock): short $x$ rows and $x$ halos, not only the solve. The strong dip at $10^4$–$10^5$ is calibrated on 4x1x1 blocks with 15–30-cell rows (probably pessimistic; block-shape test approved). Latency exposure: v2's FFT value 1.596 (replaced in v8b) |
| O-017 v8 direct, FP64 | `o017-layout-projection-v8` | weak 1.08–1.09 (flat); strong 1.10 / 1.08 / 0.85 / 0.89 / 0.92 / 1.17 / 1.51 | mixed precision is what gives the margin |
| O-017 v8b direct, mixed (**superseded by v8c**, which only changes the strong calibration points): v8 direct with the multigrid's measured latency exposure, 1.137 (interleaved base/inj pairs, np 4: lab-4 1.137 stock 20 µs, 1.165 stock 100 µs, 1.098 x16 100 µs; d1 1.084 stock, 1.033 x16; nothing else changes, and `proj.py` reproduces v8 when given 1.596) | `o017-layout-projection-v8b` (exposure `o017-mg-exposure-lab-12900k-4`, `o017-mg-exposure-lab-12900k`) | weak **1.36–1.37** at $10^3$–$10^6$ (flat); strong 1.41 / 1.37 / **0.96** / 1.00 / **1.01** / 1.33 / **1.80** at $10^3$ / $3\cdot10^3$ / $10^4$ / $3\cdot10^4$ / $10^5$ / $3\cdot10^5$ / $10^6$ | latency is 14 % / 27 % / 44 % of ours' step at $10^5$ / $3\cdot10^5$ / $10^6$ (strong), so only those points move; weak is insensitive (1.35 at exposure 2.0; strong then 0.91 at $10^5$, 1.34 at $10^6$). The exposure is measured on one node: shared-memory MPI, with 20–100 µs injected and the measured ratio applied to the network's 2 µs; it matters most at $10^6$, where latency is 44 % of ours' step. The dip at $10^4$ is compute-bound, calibrated on 4x1x1 blocks with 15–30-cell rows (explained by v8c) |
| O-017 v8b direct, FP64 (not re-measured on v8c's block shapes, so it stands) | `o017-layout-projection-v8b` | weak 1.08–1.09 (flat); strong 1.10 / 1.09 / 0.86 / 0.91 / 0.97 / 1.30 / 1.78 | as above |
| **O-017 v8c direct, mixed (primary; orch agreed 2026-12-13 02:34 UTC): v8b with ours' strong range calibrated on sized blocks. Quoted as: v8c (sized blocks; the auto grid picks them, A-028 test)** (box-spacing blocks on 2x1x2 from 8x76x8 to 96x76x96 and x4 60x76x90; each $p$ takes the nearest point in $\log n$; the latency exposure, pimpleFoam and the network as in v8b) | `o017-layout-projection-v8c` (calibration `a027-blockshape-lab-12900k-4`) | weak **1.36–1.37** (flat); strong 1.41 / 1.37 / **1.06** / 1.20 / 1.14 / 1.43 / **1.84** at $10^3$ / $3\cdot10^3$ / $10^4$ / $3\cdot10^4$ / $10^5$ / $3\cdot10^5$ / $10^6$ | at the same cells per rank, the block's shape (not its size) made v8b's dip: blocks with $x$ rows of 8–96 cells cost 10–25 % less per cell than 4x1x1's 15–30-cell rows. **Condition met** (A-028 merged, #98; orch 02:56 UTC): `test_procgrid` shows `run.dims auto` picks span ≤ 1.10 and long-$x$ blocks on the strong and weak target meshes at $10^3$–$10^6$ ranks (`a028-checks-lab-12900k-2`). **Caveat (a):** pimpleFoam's side was not re-examined except at $10^4$ (checked: 1.17). It keeps 3 size points (stock, x4, x16, its tutorial decomposition at np 4) while ours now has 10, dense in $\log n$, so ≥ 1 at every rank count rests on the 1.06 at $10^4$ against pimpleFoam's nearest of 3 points. **Checked at $10^4$** (`o017-v8c-ofcal-lab-12900k`, d1): pimpleFoam measured at its $10^4$ cells per rank (90k, SIZE 2x3, np 4, same recipe; x4 control within 0.4 % of the original) costs 3014 ns per cell against the 2635 ns v8c took from x4, so the $10^4$ point is **1.17**, not 1.06: the published row is conservative there. A 10k-per-rank point (stock at np 6) would give 1.31 at $10^5$, but it is not like for like (6 busy cores), so it is not adopted. **Caveat (b):** one desktop, np 4, 4 ranks on one node for the small blocks; FP64 not re-measured |
| **O-017 v9 (scorecard v7's mesh, 40×50×48 boxes; primary for v7; orch OK 12:17 UTC): v8c's model with ours' box 40×50×48, ours' compute re-calibrated on the same sized-block set at Ny 50, dt.ours 0.283915 (v7's), spans recomputed. PROJECTED, network ASSUMED (O-002 open)** | `o017-layout-projection-v9` (calibration `o017-v9-calib-lab-12900k-2`, exposure `o017-v9-mg-exposure-lab-12900k-2`, absolute times `o017-v9-absolute`) | strong **12.5** / 11.1 / 7.1 / 6.3 / **4.4** / 4.3 / **4.8** at $10^3$ / $3\cdot10^3$ / $10^4$ / $3\cdot10^4$ / $10^5$ / $3\cdot10^5$ / $10^6$; weak **10.6–10.7** (flat). Exposure stress 2.0: strong 3.45 / 3.07 / **3.15** at $10^5$ / $3\cdot10^5$ / $10^6$, weak 10.2–10.4 | **compute-only 15.3×; the rest of the gap to the measured 15.4× is the assumed network.** At the weak block ($p = 10^3$), each code's projected compute matches its measured desktop step within 3 % (ours 87.2 against 88.9 / 85.3 ms; pimpleFoam 937 against 963 / 957 ms). The network is 37 % of ours' projected step against 11 % of pimpleFoam's, because ours' compute is 11× cheaper. Ours is compute-bound to $3\cdot10^3$, bandwidth-bound at $3\cdot10^4$–$10^5$ and latency-bound at $\ge 3\cdot10^5$. pimpleFoam is latency-bound from $10^5$, which is why the strong ratio recovers at $10^6$. The weak problem is 4 boxes per rank for both codes: a first draft had 4.8 for ours, caught before release (the model takes it from the largest calibration point), and a full-calibration check with k forced to 4 matches to 4 digits. The calibration is conservative against v7's records (1–12 %). Caveats (a) and (b) of v8c apply |
| **O-017 v10 (scorecard v7's mesh on main d5b3e50; primary for v7 until v11, kept alongside; orch accepted 2026-12-13 15:43 UTC): v9's model unchanged (model 20bd4ce, v9's run(), spans, exposure 1.137, pimpleFoam, networks, decision B); ours re-calibrated with job 354's recipe on main d5b3e50 (A-039 stage 1); the multigrid halo term $H$ scaled by measured on/off ratios (latency by sends, 7.12 of 8; bandwidth by bytes, 6.92 of 8). PROJECTED, network ASSUMED (O-002 open)** | `o017-layout-projection-v10` (calibration `o017-v10-calib-lab-12900k-2`) | strong **12.73** / 11.45 / 7.38 / 6.73 / **4.72** / 4.68 / **5.17** at $10^3$ / $3\cdot10^3$ / $10^4$ / $3\cdot10^4$ / $10^5$ / $3\cdot10^5$ / $10^6$; weak **11.0** (10.99–11.05, flat) | **A-038 (node placement, −71 % off-node messages) is NOT credited in v10**: the model has no on-node fraction that applies to both codes. So v10's at-scale gain over v9 is only A-039 stage 1: strong +0.21 at $10^3$ to +0.40 at $10^6$, weak +0.35 (the re-calibration alone, with $H$ as v9, moves the rows by ≤ 0.06). Compute-only 15.1× (weak, $10^3$). Against mpicount the model over-counts the multigrid's messages 1.1–2.5× and its bytes 1.07–1.34×, so it is conservative. Option rows (opt-in builds, not in the base): A-042 +0.1 % weak and +1–2 % strong at $10^5$–$10^6$; A-041 −3.4 % weak, −0.8 to −2.7 % strong up to $10^5$, +4.7 % / +8.9 % at $3\cdot10^5$ / $10^6$ (latency-bound there). Caveats (a) and (b) of v8c apply |
| **O-017 v11 (A-055; primary for v7's mesh; orch accepted 2026-12-14 05:09 UTC): v10's inputs (calibration lab-2 job 385, main d5b3e50; pimpleFoam, Δt, networks, spans, exposure 1.137) with `pressure.structure` (#177): ours' multigrid messages and bytes from the solver's real hierarchy on the busiest rank (5.89 messages per cycle × level × neighbour + 4.0 per agglomeration stage; 25.5 B per face cell; A-054's FP64 levels ×2), evaluated on the pre-registered integer reference tiling; k0 split so the multigrid's collectives count once; Decision B on injection only. Node size ASSUMED (48). Pre-registered (`results/a055/prereg-v11.md`); every primary prediction hit; three tiling implementations tried, all disclosed** | `o017-layout-projection-v11` | **strong 13.02 / 11.87 / 7.88 / 7.40 / 5.42 / 5.78 / 6.21; weak 11.55–11.70 (flat)** at $10^3$ … $10^6$. Sensitivities: raw bytes strong 12.92 … 4.47 / 4.56 / 5.27, weak 11.29–11.70; vs fair-timing pimpleFoam strong 12.44 … 5.34 / 5.74 / 6.20, weak 11.07–11.21; pimpleFoam's collectives growing with $p$ (`a055-k0p-m2`, 417 → 878 per step, np 4 → 64, extrapolated): strong 25.7 (log-linear) / 112 (power law) at $10^6$ | strong: compute to $10^4$, bandwidth $3\cdot10^4$–$10^5$, latency from $3\cdot10^5$; weak: compute throughout; raw is tiling-fragile (record notes); v11b (D1 mesh, lab calibration) later |
| **O-017 v11b (A-072, HUMAN DECISION 16 Dec; primary for the headline, D1 with v9's levers; vs fair-timing pimpleFoam): v11.1's model and pimpleFoam inputs; ours re-calibrated on D1 blocks (60×50×48 box spacing) on main f2e2835a with the v9 keys and A-071's three, lab-4 job 543 (v9a2 method; 7 of 9 blocks within the spread rule, b32 and b36 excluded); Δt.ours 0.229784532; D1 reference tilings and spans; multigrid structure constants refitted on host6 job 021 (5.8643 / 3.2857 / 24.641, #215). Pre-registered. PROJECTED, network ASSUMED, node size ASSUMED (48)** | `o017-layout-projection-v11b` | **strong 9.66 / 8.85 / 6.17 / 5.69 / 4.33 / 4.58 / 5.06; weak 8.59–8.64 (flat)** at $10^3$ … $10^6$: −18 % to −23 % against v11.1's same row (12.44 / 11.37 / 7.58 / 7.18 / 5.34 / 5.72 / 6.18; weak 11.07–11.17). Sensitivities: raw bytes strong 9.52 … 3.10 / 3.58 / 3.72, weak 8.24–8.60; ours' multigrid bytes ×1.136 at $p \ge 64$ (host6's np-64 residual after the refit) strong 9.52 … 4.16 / 4.43 / 4.94, weak 8.39–8.44; vs stock timing strong 10.11 … 4.40 / 4.61 / 5.07, weak 8.97–9.02 | strong: compute to $10^4$, bandwidth $3\cdot10^4$–$10^5$, latency from $3\cdot10^5$; weak: compute throughout. Predictions: the four point ranges hit; the strong $R(10^6)/R(10^5)$ came out 1.17, not ≈ 1.4; "constants kept" and "every block ≤ 5 %" missed. With b32 and b36 put back (post hoc, not gated) only strong $3\cdot10^4$ moves (+2.6 %). The np-64 bytes residual grows with $p$, so the under-count at $10^5$–$10^6$ may be larger than ×1.136. **Explained after publication** (desk, not pre-registered; `a072-mg-bytes-residual-desk`): the model's bytes miss the x ghost columns in the z exchanges and one more exchange per cycle on each level above an agglomeration; with both, measured / model is 0.997 / 1.003 / 1.011 at np 4 / 16 / 64, and v11b's primary would be strong 4.22 / 4.43 / 4.84 at $10^5$ / $3\cdot10^5$ / $10^6$ (−2.5 / −3.3 / −4.3 %), weak +0.5 %, Decision B still PASS (1.15; 1.00). Corrected in the model (#218): v11b.1, next row |
| **O-017 v11b.1 (A-072 follow-up; orch's decision (a) and Aniruddh's HUMAN DECISION, 16 Dec; primary for the headline): v11b's inputs and rows with ours' multigrid bytes corrected in `bench/model` (#218): a z exchange sends whole planes, the 2G x ghost columns included; a level directly above an agglomeration makes one more exchange per cycle (×7/6); bytes constant refitted 24.641 → 23.074 on host6 job 021 (busiest-rank bytes 0.974 / 1.040 / 1.136 → 0.997 / 1.003 / 1.011 of the measured at np 4 / 16 / 64). v11b's ×1.136 sensitivity row dropped (its reason is fixed). Desk only; computed after v11b was verified, not pre-registered. PROJECTED, network ASSUMED, node size ASSUMED (48)** | `o017-layout-projection-v11b1` (desk check `a072-mg-bytes-residual-desk`) | **strong 9.70 / 8.90 / 6.19 / 5.66 / 4.22 / 4.43 / 4.84; weak 8.63–8.69 (flat)** at $10^3$ … $10^6$: against v11b +0.4 % to −0.5 % up to $3\cdot10^4$, −2.5 / −3.3 / −4.3 % at $10^5$ / $3\cdot10^5$ / $10^6$, weak +0.5 %. Sensitivities: raw bytes strong 9.52 … 2.76 / 3.08 / 3.14 (−10.7 to −15.6 % against v11b's raw row: raw charges the narrow coarse levels in full), weak 8.19–8.63; vs stock timing strong 10.16 … 4.29 / 4.46 / 4.86, weak 9.01–9.06 | as v11b: strong compute to $10^4$, bandwidth $3\cdot10^4$–$10^5$, latency from $3\cdot10^5$; weak compute throughout. At $10^6$ v11b's ×1.136 row (4.94) sat above the corrected value (4.84): it did not fully bracket the under-count |
| O-017 v8 F-based (v4–v7's method, for continuity) | `o017-layout-projection-v8` | mixed: weak 1.42–1.47, strong 1.52 / 1.47 / 1.11 / 1.12 / 1.12 / 1.37 / 1.75; FP64: weak 1.18–1.23 | optimistic by the layout effect, as v4–v7 |

**Decision B: "asymptotically ≥ 1" as a rule** (Aniruddh via orch, 2026-12-13 04:09 UTC; ADR-0009 amendment 3, PR #101, accepted
by orch on 2026-12-13). With $R$ = pimpleFoam ÷ ours (PROJECTED) the rule is:
1. $R(10^6) \ge 1$;
2. $R(10^6)/R(10^5) \ge 0.85$;
3. both conditions on both network models (injection-bound and bisection-bound), for weak and strong scaling.

Verdict (`o017-v8c-decisionB-networks`, PROJECTED, networks ASSUMED): **PASS in all 8 cells**.

| precision | kind | $R(10^6)$ | $R(10^6)/R(10^5)$ | injection | bisection |
|---|---|---|---|---|---|
| mixed (v8c, primary) | strong | 1.84 | 1.62 | PASS | PASS |
| mixed (v8c) | weak | 1.37 | 1.00 | PASS | PASS |
| FP64 (v8b calibration) | strong | 1.78 | 1.82 | PASS | PASS |
| FP64 (v8b calibration) | weak | 1.09 | 1.00 | PASS | PASS |

The two networks give identical rows: the bisection model charges all-to-all bytes only, and neither the multigrid route nor pimpleFoam has
one. So for halo-only codes the bisection cell is not independent evidence: the model does not charge halo traffic that crosses the
bisection, and assumes topology-aware rank placement (ADR-0009 amendment 3). The same record's control on the FFT layout shows the model
does bite there (weak $R(10^6)$ 0.28 → 0.15). v8c's caveats (a) and (b) apply.

**Decision B on v9** (scorecard v7's mesh; `o017-layout-projection-v9`, PROJECTED, networks ASSUMED): **PASS in all 8 cells.**

| kind | $R(10^6)$ | $R(10^6)/R(10^5)$ | injection | bisection |
|---|---|---|---|---|
| strong | 4.77 | 1.09 | PASS | PASS |
| weak | 10.63 | 1.00 | PASS | PASS |

The same caveat applies: the bisection rows equal the injection rows, so they are not independent evidence for a halo-only code. For
information only, outside the rule: at the 2.0 latency-exposure stress, strong $R(10^6)/R(10^5)$ is 0.91 and weak 1.00.

**Decision B on v10** (scorecard v7's mesh on main d5b3e50; `o017-layout-projection-v10`, PROJECTED, networks ASSUMED): **PASS in all 8
cells**; the bisection rows again equal the injection rows. **A-038 is not credited** (see the v10 row).

| kind | $R(10^6)$ | $R(10^6)/R(10^5)$ | injection | bisection |
|---|---|---|---|---|
| strong | 5.17 | 1.09 | PASS | PASS |
| weak | 10.99 | 1.00 | PASS | PASS |

**Decision B on v11** (`o017-layout-projection-v11`, PROJECTED, network ASSUMED, node size ASSUMED; injection network only, because in
v10 the bisection row equalled injection by construction): **PASS, strong and weak, on the primary and on the raw-bytes sensitivity.**

| row | kind | $R(10^5)$ | $R(10^6)$ | $R(10^6)/R(10^5)$ | verdict |
|---|---|---|---|---|---|
| node share (primary) | strong | 5.42 | 6.21 | 1.15 | PASS |
| node share (primary) | weak | 11.67 | 11.57 | 0.99 | PASS |
| raw bytes (sensitivity) | strong | 4.47 | 5.27 | 1.18 | PASS |
| raw bytes (sensitivity) | weak | 11.50 | 11.29 | 0.98 | PASS |

**Decision B on v11b** (`o017-layout-projection-v11b`, PROJECTED, network ASSUMED, node size ASSUMED; injection network): **PASS, strong
and weak, on all four gated rows.**

| row | kind | $R(10^5)$ | $R(10^6)$ | $R(10^6)/R(10^5)$ | verdict |
|---|---|---|---|---|---|
| node share, vs fair-timing pimpleFoam (primary) | strong | 4.33 | 5.06 | 1.17 | PASS |
| node share, vs fair-timing pimpleFoam (primary) | weak | 8.60 | 8.60 | 1.00 | PASS |
| raw bytes, fair (sensitivity) | strong | 3.10 | 3.72 | 1.20 | PASS |
| raw bytes, fair (sensitivity) | weak | 8.47 | 8.29 | 0.98 | PASS |
| ours' multigrid bytes ×1.136 at $p \ge 64$, fair (sensitivity) | strong | 4.16 | 4.94 | 1.19 | PASS |
| ours' multigrid bytes ×1.136 at $p \ge 64$, fair (sensitivity) | weak | 8.39 | 8.40 | 1.00 | PASS |
| node share, vs stock tutorial timing | strong | 4.40 | 5.07 | 1.15 | PASS |
| node share, vs stock tutorial timing | weak | 8.97 | 8.97 | 1.00 | PASS |

**Decision B on v11b.1** (`o017-layout-projection-v11b1`, PROJECTED, network ASSUMED, node size ASSUMED; injection network): **PASS,
strong and weak, on all three gated rows** (v11b's, without the dropped ×1.136 row).

| row | kind | $R(10^5)$ | $R(10^6)$ | $R(10^6)/R(10^5)$ | verdict |
|---|---|---|---|---|---|
| node share, vs fair-timing pimpleFoam (primary) | strong | 4.22 | 4.84 | 1.15 | PASS |
| node share, vs fair-timing pimpleFoam (primary) | weak | 8.64 | 8.64 | 1.00 | PASS |
| raw bytes, fair (sensitivity) | strong | 2.76 | 3.14 | 1.14 | PASS |
| raw bytes, fair (sensitivity) | weak | 8.46 | 8.23 | 0.97 | PASS |
| node share, vs stock tutorial timing | strong | 4.29 | 4.86 | 1.13 | PASS |
| node share, vs stock tutorial timing | weak | 9.02 | 9.01 | 1.00 | PASS |

**Open model items** (protected work in `bench/model`, after O-002):
- **On-node fraction:** an input for the share of halo messages that stay on a node, applied to both codes. It is needed before A-038
  (or pimpleFoam's own placement) can be credited.
- **`poisson_frac` 0:** v9's and v10's run() pass the multigrid span as `cost_factor` with `poisson_frac` 0, so the span does not reach
  the compute term. With 0.275 the strong ratio at $10^6$ moves by about 0.1 %. Kept for continuity with v9.

## 5. Baseline facts that changed a number

| fact (task) | what it changed | numbers | record |
|---|---|---|---|
| Stock `Allrun` starts pimpleFoam from a cell-scrambled velocity (`renumberMesh -constant`) (T-002) | OpenFOAM runs now start from a consistent field (PR #7); it does not explain the low $\mathrm{Re}_\tau$ | stock start: $\mathrm{Re}_\tau$ 676 ($t$ 0–100), 286 (200–400), 326 (400–600), 347–355 (600–1000): a ≈600-unit transient; consistent start 345.06, as the salvaged 344.9 | `t002-of-stock-full`, `o007-of-consistent` |
| pimpleFoam's ≈12 % low $\mathrm{Re}_\tau$ is its numerics on this mesh (O-007) | the accuracy bar is pimpleFoam's own error table | window (500, 1500]: stock 347.4; $\Delta t$ 0.1: 350.8; ddtCorr off: 354.7; tight coupling: 347.7; no SGS: 353.5 | `o007-of-*` |
| Largest accurate pimpleFoam $\Delta t$ is the stock 0.2 (A-009) | the cost side uses $\Delta t$ 0.2, no handicap | $\mathrm{Re}_\tau$ 350.8 / 345.4 / 342.5 / 337.0 at $\Delta t$ 0.1 / 0.2 / 0.3 / 0.4 | `o007-of-dt01`, `o007-of-consistent`, `a009-of-dt03`, `a009-of-dt04` |
| pimpleFoam passes B.3b (a) and (b) on both pairs (A-011) | removes the "B.3b applies to ours only" limitation; ours fails (a) on 40×50×60 → 60×76×90 | 40×50×30 → 60×76×45: every $\varepsilon$ improves. 40×50×60 → 60×76×90: every $\varepsilon$ improves, $\mathrm{Re}_\tau$ 377.7 → 384.8. pimpleFoam's $\varepsilon_{U^+}$ on 40×50×60 is 0.016 (stock 0.105) | `a011-of-60x76x45`, `a011-of-40x50x60`, `a011-of-60x76x90` (a np-8 duplicate on lab-4 is bitwise identical: deterministic, so no spread; np-6 spread run pending) |
| `all` is time-converged at CFL 1 (O-016) | the scorecard's CFL-1 accuracy evidence stands; `last`'s shift is splitting error | CFL 1 → 0.5: $\varepsilon_{U^+}$ 0.050 → 0.048, $\mathrm{Re}_\tau$ 399.7 → 399.1, all within noise | `o016-cfl05-m60x76x90` |
| The strict accuracy gate fails parity (O-005) | to pass, ours must beat pimpleFoam by ≈ $2\sigma - 0.01$ per quantity | pimpleFoam scored against itself fails $u'$, $v'$, $w'$, $uv$ | `o005-null-test` |
| The halves-σ underestimates the run-to-run spread of $\varepsilon_{U^+}$ (A-011) | a $U^+$ difference of a few $\sigma_\text{comb}$ between two runs is not by itself evidence of a solver difference; B.3b part (a) can flip on $U^+$ by chaos alone | two pimpleFoam runs of 60×76×90 differing only by round-off (np 8 vs np 6): $\varepsilon_{U^+}$ 0.0142 vs 0.0177, $2.1\,\sigma_\text{comb}$; the other quantities 0.4–1.1 $\sigma_\text{comb}$. B.3b still passes with either run. Scorecard v3's refinement run differs from v2's in $U^+$ by $2.65\,\sigma_\text{comb}$ (toward the DNS) | `a011-of-60x76x90-np6`, `a014-v3-ref2-90x114x135-lab-12900k-2` |
| The tutorial runs 3.0 % below the DNS flow rate (O-001) | read $\mathrm{Re}_\tau$ errors against ≈382 (ESTIMATE), not 392 | $\mathrm{Re}_b$ 13350 vs 13764 (−3.0 %); implied $\mathrm{Re}_\tau \approx 382$ (ESTIMATE, Dean's exponent) | `o001-flow-rate-estimate` |
| A coarser accuracy mesh, 40×50×48, passes every gate with the face statistic (A-036; the statistic is Aniruddh's decision, fixed before any run) | the cell ratio can fall from 6.84 to 1.60. Confirmed on an independent realisation (`run.noise` 0.29, drawn once, orch's decision): every gate passes again (`a036-c1-confirmation-noise029`), so scorecard v7 times it. A third realisation fails B.3b(a) on $u'^+$: passes B.3b in 4 of 5 independent realisations (R1, R2, R4, R5 pass; R3 fails; R4–R5 were run after R3's result); urms+ worsens under refinement in all five, by +0.011 pooled (+0.002 to +0.016; face statistic), which exceeds the between-realisation noise of the mean (2σ ≈ 0.006); records `a042-fused-reductions-gates` (R3), `c1-r4-r5-realisations` (R4, R5). v7 needs its own pre-registration (no speedup claimed yet) | B.1 $w'^+$ ε + 2σ 0.091 / 0.145; B.3b(a) $u'^+$ +0.0162 / 0.0166 (margin 0.0004), $U^+$ −0.0074; 590 passes. 40×50×40 fails B.3b(a) on $U^+$ (+0.0057 / 0.0043), as predicted. With the centre statistic both fail | `a036-cell-ratio-candidates-lab-12900k-2`, `a036-c1-confirmation-noise029`, `a042-fused-reductions-gates` |

## 6. Secondary analysis: fluctuations in the DNS's wall units (post-hoc, NOT CLAIMED)

_Aniruddh's decision (2026-12-13, "middle path"): B.1 keeps each code's own $u_\tau$ for every claim; the spec and ADR-0003 are unchanged
and every scorecard above stands. This section is secondary and post-hoc, and nothing in it is claimed. The question it raises goes to
Prof. Konduri (T-020). Record: `o019-secondary-normalisation`; context: [`cell-ratio.md`](cell-ratio.md) (O-019)._

pimpleFoam's $\mathrm{Re}_\tau$ is 12.6 % low on its own mesh. Dividing by its own $u_\tau$ inflates its fluctuations in wall units by
1.144, which hides part of their deficit. Scaling both codes with the DNS's $u_\tau$ ($\mathrm{Re}_\tau$ 392.24) separates the
fluctuation error from the wall-shear error:

| ε (σ) | normalisation | $U^+$ | $u'^+$ | $v'^+$ | $w'^+$ | $-\overline{u'v'}^+$ |
|---|---|---|---|---|---|---|
| pimpleFoam 40×50×30 (the bar − 0.01) | own $u_\tau$ (the gate) | 0.105 | 0.179 | 0.186 | 0.135 | 0.072 |
| | DNS $u_\tau$ | 0.034 | 0.106 | 0.278 | 0.238 | 0.252 |
| ours 40×50×30 | own $u_\tau$ (the gate) | 0.025 | 0.082 | 0.152 | **0.202 (fails)** | 0.026 |
| | DNS $u_\tau$ | 0.031 | 0.083 | 0.157 | 0.207 (passes) | 0.036 |

- With the DNS $u_\tau$ the bar is recomputed the same way (pimpleFoam's ε + 0.01). On pimpleFoam's own mesh, ours would then pass B.1
  on every quantity, and the $U^+$ bar tightens from 0.115 to 0.044 (ours 0.031–0.034 on every mesh).
- The refinement gate's $u'^+$ problem stays: 40×50×60 → 60×76×90 fails B.3b(a) in both normalisations. In the DNS normalisation the
  v4 gate pair 60×76×90 → 90×114×135 would also fail it, by 0.0006 (+0.0149 against $2\sigma_\text{comb}$ 0.0143).
- So the normalisation alone would not settle the cell ratio.
- **Exploratory 40×50×30 → 60×76×45** (`o019-x45-exploratory-lab-12900k-2`, not claimed), the refinement partner of pimpleFoam's mesh:
  - in the DNS's $u_\tau$ the pair passes B.3b(a) on every quantity, and $U^+$ is unchanged (0.0317 → 0.0310);
  - in own $u_\tau$ it fails on $U^+$ (+0.0189 against $2\sigma_\text{comb}$ 0.0029), because $\mathrm{Re}_\tau$ rises from 389 to 397;
    $u'^+$ passes;
  - 60×76×45 itself fails B.1 on $w'^+$ with the centre statistic (0.136 ± 0.006 against 0.145) and passes with the face statistic
    (0.101).
  - In own units the $U^+$ error moves by about 0.0024 per unit of $\mathrm{Re}_\tau$, against a halves' σ of about 0.001–0.002. The
    refinement test on $U^+$ therefore mostly measures how much $u_\tau$ drifts between meshes ([`cell-ratio.md`](cell-ratio.md)). This
    risk is in A-036's pre-registered predictions.

## 7. External re-audit of main @ 88c9bb35: the bug-fix batches (14 Dec)

**The instruction** (Aniruddh ~11:20 UTC 14 Dec, relayed by orch at 11:23):
- bug fixes only: no new levers and no default flips, so A-046, A-050 and A-051 stay opt-in;
- each claim verified first, and `REJECTED:` with evidence if it is false;
- one regression test per fix, failing before the fix and passing after;
- solver PRs bitwise on the headline configuration: `restart.bin` identical to main on D1 60×50×48, 40 steps, v9 keys and default keys, np 1 and 4. Batch C is exempt.

| batch (task, PR) | what changed | verdict | effect on the headline (record) |
|---|---|---|---|
| A (A-061, #190; A9 docs #194) | solver correctness: W-cycle FP64 hand-off rhs ring, one cell in $y$, teardown guards, atomic restart pair, telemetry, `fbuf` stride, extrapolated guess, wisdom overflow; A9 model limits documented, code unchanged | fixed, each with a test. REJECTED: the top-wall defect spike and A2's null-vector item. A6 kept as hardening | none: `restart.bin` bitwise ×4 vs main |
| B (A-062, #188, protected; ADR note #191) | `score.py`, `compare.py`: halves in their own wall units; refinement growth counts only when resolved, else INCOMPLETE; $\mathrm{Re}_\tau$ and window checked on the hold-out and refined runs; spread on time per step; `expanduser` | fixed; B2 and B7 stay proposals | v8-ofhyg and v9a2 re-scored on the same records: both still CLAIMABLE, speedups unchanged (`a062-rescore-v8-v9a2`) |
| C (A-063, #196) | C1a: `cfl()` becomes pimpleFoam's per-cell Courant number, symmetric in $y$ (the old form scored a mirrored field 7.4 % higher). C1b: explicit-diffusion limit. C3: the face statistic's $v'$ interpolated to the centres as an rms, not a variance. C2: WALE's $+10^{-15}$ | C1 and C3 verified and fixed. C2 REJECTED: it is OpenFOAM's own `small`, kept so both codes run the same LES model. Aniruddh: `time.cfl` stays 1.0, accuracy gates only, no v9.1 re-time ("1 + b", then "A", 14 Dec). The D1 v9-key gates all PASS on main's `score.py`; goldens v9 and v9-restart re-blessed (`a063-regate-v9keys-lab-12900k-4`) | **none measurable.** Window-mean $\Delta t$ against v9: +0.63 % (base), −0.77 % (refined), −0.79 % (590); realisation noise 0.67 %. Time per step: no exchange or reduction added; not re-timed. v9a2 stays the headline: it was measured with the old controller, and the corrected one gives the same $\Delta t$ within noise. The corrected/old (new ÷ old) peak-CFL ratio varies from field to field, **0.90–1.08 over the 10 sampled fields** (9 across the base window, mean 0.977, plus v9's spin-up end), so no single factor describes it. **Pre-registered $\Delta t$ −7 % (−5 to −10 %): MISSED.** It came from that one spin-up field (ratio 1.08, `a063-c1-dt-check-lab-12900k-4`, which now carries a correction note). The peak cell moves between the walls from field to field, and C1a's face average lowers isolated peaks. C1b does not bind (0.24 vs 2.51). C3 alone moves $\varepsilon_{v_\text{rms}^+}$ by +0.0005 / +0.0004 / +0.0001 on the new runs (+0.0006 / +0.0003 / +0.0002 on v9's, `a063-c3-vrms-desk-rescore`), within the pre-registered +0.001. Base $\varepsilon_{v_\text{rms}^+}$ is 0.0743 against v9a2's 0.0713; the rest of the difference is a new realisation, within $k\sigma$ |
| D (A-064, #193, protected; D3 #195, #215; MG bytes #218) | `bench/model`: weak reference tilings the solver accepts (nearest legal $q$); the coarsest level's ghost exchange counted. D3 (`structure` into the spec): #215, merged 16 Dec (e8ca69a3), with v11b's refitted constants. MG bytes (#218, A-072): the z exchanges' ghost columns and one more exchange above each agglomeration; bytes constant 23.074 (v11b.1) | fixed | PROJECTED only. v11.1 (`o017-layout-projection-v11-1`) moved weak $3\cdot10^4$–$3\cdot10^5$ by −0.60 % to −0.16 % and every other point by under 0.5 %. Decision B still PASSes |
| E (A-065, #189) | `bench/mpicount`: `MPI_Sendrecv` counts its receive side, including a `MPI_PROC_NULL` destination with a valid source | fixed | none (a counting tool) |
| F (A-066, #192, approved) | tests portable to MPICH, the ctest `-j` race, v9 golden tests, unknown config keys rejected, OpenMP claims made honest; `core::abortAll` so every rank prints why it aborts (under MPICH the reason was lost) | fixed. REJECTED in part: F1's cause (MPICH's Hydra accepts `--map-by :OVERSUBSCRIBE`) | none: `restart.bin` bitwise ×4 vs main |
| G (A-060, #187) | factual corrections to this ledger and the T-020 draft | done | none |

## Gaps before the PDF
- **Higher core counts (new, 15 Dec):** Aniruddh added `host6`, a shared node with 2 Xeon Silver 4410T packages and 20 cores
  (`aniruddh-lab-xeon4410t-1`), for scaling across 2 packages (A-068). So far only its memory bandwidth is measured: 45.4 GB/s on one
  package and 83.2 GB/s on both. Only 2 of its 8 DDR5 channels per package are populated (`h6-triad-s0`, `h6-triad-2s`, and
  `h6-triad-s1curve` for package 1 at 1–8 ranks). OpenFOAM v2606 is built there, and both codes run at every size (untimed checks).
  **Result (16 Dec; §1 row `scorecard-h6-v9keys-ofhyg-card-np1-16`, record `h6-scaling`):** jobs 013 and 017 ran 09:43 UTC 15 Dec to
  01:57 UTC 16 Dec under Aniruddh's "accept and filter" rule: another user's service and sweeps share the node, and an unclean
  repeat is re-timed at most twice, then FAILED, never dropped.
  - **The registered headline, x16 at 18 ranks, FAILED for both codes**, so the registered card is NOT CLAIMABLE. Package 0, with 9 of
    the 18 ranks, throttled in 2–3 of 5 np-18 repeats in the main round (88–93 °C) and in all 5 in each back-to-back re-time round
    (99–100 °C), on a quiet node: its own heat, not a co-tenant.
  - **Aniruddh then limited the card to np 1–16** (orch 01:42 UTC 16 Dec), a deviation disclosed on the card. score.py on it:
    CLAIMABLE [NOT REPLICATED], **9.38× at x16 np 16**, single machine. OF x4 np 16 is FAILED and disclosed.
  - The ratio grows with size (stock 4.8–7.1, x4 8.4–8.5, x16 9.4–11.2). At stock it falls with np because ours' small grid scales
    worse than pimpleFoam on this node.
  - These records carry no `--mpicount` profile, so they do not feed the large-$p$ projection.
  host6 is the only cluster node we may use; multi-node access is not expected (Aniruddh, 15 Dec, via orch). So host6 measures scaling
  inside one node (18 ranks measured, 16 on the card, over 2 packages), and every at-scale number in this ledger stays a projection with an ASSUMED
  network (O-002).
- **At scale on the headline mesh and configuration (v11b, v11b.1):** done 16 Dec (§4, `o017-layout-projection-v11b` and
  `-v11b1`, PROJECTED). v11b's ×1.136 multigrid-bytes residual at np 64 was explained after publication by two terms the model's bytes
  missed (`a072-mg-bytes-residual-desk`) and fixed in the model (#218); v11b.1 is v11b with it, at most −4.3 % (strong $10^6$),
  Decision B still passing. Open: b32 and b36 exceeded the spread rule on lab-4 and were excluded (b36 bimodal, not diagnosed).
- **Projections and A-005:** done in v8 (§4), which is also the first projection calibrated on the multigrid runs themselves.
- **Strong dip at $10^4$–$10^5$ (v8b):** explained by block shape (A-027); v8c is primary; its condition (the auto grid picks sized blocks) is met by A-028 (§4).
  - Symmetric pimpleFoam check: done at $10^4$ (1.17 with a like-for-like pimpleFoam point, against the published 1.06; `o017-v8c-ofcal-lab-12900k`). $10^5$ needs a mesh smaller than stock at np 4, which tiling cannot make.
- **Multigrid latency exposure:** done. It is 1.03–1.17 on 2 machines, 2 sizes and 2 delays, and v8b uses it (§4). The
  "pending" label is off.
- **FFT latency exposure, 1.596 (v2, d1) vs 0.843 (v8, lab-4): explained.** The cause is drift between sequential base and inj
  blocks, not the build or the machine (`o017-mg-exposure-lab-12900k`, d1 job 330):
  - interleaved, the FFT exposure is 0.64 (a43b709) and 0.76 (v2's own binary) on d1, and 0.87 on lab-4;
  - replaying job 140's order (base ×3, then inj ×3) with v2's binary gives 1.33. Its inj runs rise from 31.59 to 32.58 ms as the
    package heats from 37 to 90 °C, and the injected delay is only 4.7 % of the FFT step.
  - pimpleFoam's 0.989 (also sequential) is robust: its injected delay is 177 % of its step.
  - So 1.596 was conservative for ours in every FFT and v4–v8 projection; those rows are left as they are.
- Register or drop: done. Registered: `a003-procgrid-projection`, `o014-openmp-layout-lab-12900k` (the original outputs) and
  `o001-flow-rate-estimate`. Dropped: A-001's "before" ratio, which has no record.

# Phase 1 report: a bespoke LES solver for turbulent channel flow at $\mathrm{Re}_\tau = 395$ (T-020, DRAFT 2026-12-14)

> **Headline (Aniruddh's decision, 14 December ~10:50 UTC, relayed by orch: "Switch to v9."): 11.29× and 11.28× vs OpenFOAM
> (tutorial settings, fair timing), on 60×50×48 (cell ratio 2.40), CLAIMABLE, replicated** (scorecard v9, second attempt, scored on
> main's spec, `scorecard-v9-d1-levers-ofhyg-a2`, §1). x16 on 4 cores, two identical desktops (lab-4, lab-2), 0 % apart. v9 is the D1
> mesh plus three merged levers (A-046, A-050, A-051), opt-in when it was measured and main's default since 16 Dec (A-071). It
> passed on its second attempt, after Aniruddh overrode the no-retry rule and the timing procedure was fixed for both codes (§1, v9
> disclosure 2). "Fair timing" means the tutorial's settings and
> numerics, timed without its per-step function object, with `runTimeModifiable false`, and with the log written to a file. The
> baseline ladder (stock, fair, tuned) and the disclosures that travel with the number are in §1. The stock and tuned rows were
> measured with v8; there is no v9 card against them. Scorecard v8 (9.13× / 9.22× vs fair timing, `scorecard-v8-ofhyg`) is the
> previous headline and stays CLAIMABLE. Scorecard v7 (15.39× / 15.93× vs stock tutorial timing) is an earlier result.
> The story below is kept in the order it happened.
>
> **Draft for review by both humans** (T-020's definition of done). The evidence is complete as of 12 December:
> - **Scorecard v2** (`scorecard-v2-o014`, §4.1): every gate passes on the scorecard mesh (60×76×90), and the verdict is
>   **CLAIMABLE [NOT REPLICATED: 1 machine]**. It is measured on one lab desktop (i9-12900K): in Phase 1 one machine suffices,
>   labelled NOT REPLICATED (ADR-0007 C.6 amendment, Aniruddh's decision).
> - **Build cross-check** (`crosscheck-x16-o014`): the desktop re-times the laptop's 11 December x16 point, and the two machines agree
>   within 6 % (§4.1).
>
> All ADR and gate PRs are approved and merged (#16, #26, #28, #30, #35, #45, #48).
>
> **Update, 13 December:** the scale route was chosen and built: a halo-only multigrid pressure solve (ADR-0009, §7). Its projection
> no longer decays with the core count. Scorecard v3 re-runs every gate with it (`scorecard-v3-a014`). Its evidence meets every gate
> (CLAIMABLE [NOT REPLICATED: 1 machine]), and what it shows is **0.96× at x16 on 4 cores: a 4 % slowdown against pimpleFoam on one
> desktop**, not a speedup. On one desktop the FP64 multigrid costs more than the FFT solve it replaces, because out of
> cache it is memory-bandwidth-bound. So v2's 1.26× becomes 0.96× there. The multigrid was chosen for $10^3$–$10^6$ cores, not one node.
>
> **Later on 13 December: scorecard v4** (`scorecard-v4-a025`, §7). It re-runs every gate with FP32 multigrid cycles (ADR-0009
> amendment 2) and the vectorised momentum kernel (A-005). It is **CLAIMABLE, replicated on 2 identical machines (same model)**:
> **1.43× at x16 on 4 cores on both desktops** (disagreement 1 %). This is the first replicated claim, and it uses the multigrid route.
>
> **Then scorecard v5** (`scorecard-v5-a029`, §7). It adds two changes measured after v4: a fused FP32-cycle outer loop (A-026) and a
> process-grid chooser that picks the multigrid's blocks by modelled cost (A-028). It is **CLAIMABLE, replicated: 1.51× and 1.54× at x16
> on 4 cores** (disagreement 2 %). Its gates are v4's, reused because the same grids give bitwise-identical results.
>
> **Then scorecard v6** (`scorecard-v6-a033`, §7). It adds three changes that cut memory traffic and leave the results bitwise
> identical: the multigrid smoother's sweep pair in one pass (A-030), the residual restricted row by row (A-031) and the projection in
> fewer passes (A-032). It is **CLAIMABLE, replicated: 1.72× and 1.76× at x16 on 4 cores** (disagreement 2 %). The step ratio against
> v5 was predicted (0.877) before the runs and measured at 0.880 and 0.874.
>
> **Then scorecard v7** (`scorecard-v7-a036`, §7). Ours runs on a coarser mesh: 40×50×48 per box, i.e. 1.60× pimpleFoam's cells
> instead of 6.84×. The mesh was selected in A-036 and confirmed on an independent realisation, and every gate was rerun with the face
> statistic (disclosed, §1). Refinement: it passes B.3b in 4 of 5 independent realisations (R1, R2, R4, R5 pass; R3 fails; R4–R5 were run after R3's result); urms+ worsens under refinement in all five, by +0.011 pooled (+0.002 to +0.016; face statistic), which exceeds the between-realisation noise of the mean (2σ ≈ 0.006); records `a042-fused-reductions-gates` (R3), `c1-r4-r5-realisations` (R4, R5). On 14 December Aniruddh chose
> v8's mesh (D1) for the headline, and later that day v9 on the same mesh (top). The v7 card is **CLAIMABLE, replicated: 15.39× and 15.93× at x16 on 4 cores** (disagreement 3 %). The jump
> from v6 is mostly the mesh, not new code (§1). The pre-registered prediction, 11.9× / 12.2×, missed on the fast side. At scale, on
> the same mesh (projection v11, which corrects the model's multigrid terms for ours after the external review; PROJECTED, network
> ASSUMED, node size ASSUMED, O-002 open; based on v7's mesh calibration), the ratio is 13.0× at $10^3$ ranks, then 5.4× / 6.2× at
> $10^5$ / $10^6$ (strong), and 11.6×, flat (weak) (§1, §5). Node placement (A-038) is not credited in it. v10 (12.7×, 4.7× / 5.2×,
> 11.0×) is kept alongside. A re-projection on the headline mesh and configuration (v9) is a later item.
>
> **Then, on 14 December, scorecards v8 and v9** (§1). v8 moves ours to the D1 mesh, 60×50×48 (cell ratio 2.40), where every error
> falls under refinement, with A-049 on: **9.58× / 9.66× vs stock tutorial timing and 9.13× / 9.22× vs fair timing**, CLAIMABLE and
> replicated (the headline from ~04:15 UTC). v9 adds three merged levers on the same mesh. Its first attempt failed the spread rule at
> two points (NOT CLAIMABLE); its second, after a pre-registered diagnosis and a timing procedure applied to both codes, is **CLAIMABLE,
> replicated: 11.29× / 11.28× vs fair timing**, the headline since ~10:50 UTC.
>
> Every number links to a run record (`collab.py run show <name>`) or a report. Speedup ratios are quoted only from the CLAIMABLE
> scorecards v2 (1.26×) and v3 (0.96×, a slowdown), as single-machine results, and v4 (1.43×), v5 (1.51× / 1.54×), v6 (1.72× /
> 1.76×), v7 (15.39× / 15.93×), v8 (9.58× / 9.66× vs stock; 9.13× / 9.22× vs fair timing, the previous headline) and v9's second attempt
> (11.29× / 11.28× vs fair timing, the headline), each replicated on 2 identical machines (ADR-0007). Projected numbers are labelled PROJECTED.
>
> **Every speedup names its baseline.** The headline is vs OpenFOAM with **fair timing**. The §1 ladder adds stock and tuned OpenFOAM
> (ADR-0004 rule 2: solver tolerances, GAMG settings and decomposition, selected by a pre-registered rule), measured with v8: there is
> no v9 card against stock or tuned OpenFOAM. **Stock tutorial timing**
> means the openfoam.com `pimpleFoam` tutorial's settings timed with its `fieldAverage1` function object on, `runTimeModifiable true`,
> and each step's log through `tee` (an external review, 2026-12-13). Scorecards v2–v7, every per-point table after §1 and the §5
> projections before v11b are vs stock tutorial timing, and are labelled so. v11b (§5, 16 Dec) is vs fair timing, like the headline.

## 1. Summary
**The headline** (measured, vs fair-timing OpenFOAM) and **the at-scale projection** (PROJECTED, v11b vs fair-timing OpenFOAM, §5).
- **Headline, replicated on 2 identical desktops (same model): 11.29× and 11.28× vs OpenFOAM (tutorial settings, fair timing), on
  60×50×48 (cell ratio 2.40), CLAIMABLE** (scorecard v9, second attempt, on main's spec, `scorecard-v9-d1-levers-ofhyg-a2`; spec
  559e65a1eaf3). Aniruddh's decision, 14 Dec ~10:50 UTC ("Switch to v9."); orch recomputed the card from the raw runs.
  - At x16 on 4 cores, ours costs 11.29× (lab-4) and 11.28× (lab-2) less per eddy turnover than pimpleFoam at matched accuracy (0 % apart).
  - **Configuration:** the D1 mesh with A-049 (`momentum.reciprocal`, main's default), plus the merged levers A-046 (FP32 RK
    tendencies), A-050 (division-free projection) and A-051 (fused RK stage), set on in every ours run of the card; the card's gates ran
    with them on. They were opt-in keys then and are main's default since 16 Dec (A-071, below).
  - **How the number is made** (x16, 4 cores, measured; $c$ = time per step ÷ cells):
    $$S = \frac{c_\mathrm{OF}}{c_\mathrm{ours}} \cdot \frac{N_\mathrm{OF}}{N_\mathrm{ours}} \cdot \frac{\Delta t_\mathrm{ours}}{\Delta t_\mathrm{OF}}
    = \frac{972\ \mathrm{ns}}{41.0\ \mathrm{ns}} \cdot \frac{1}{2.40} \cdot \frac{0.2283}{0.2} = 23.73 \times 0.417 \times 1.142 = 11.29$$
    On lab-2: 971.5 ns ÷ 41.0 ns = 23.71, and 23.71 × 0.417 × 1.142 = 11.28.
  - Both codes' series were re-timed for this card under the fixed procedure (v9 disclosure 2): ours `v9a2-phaseb-lab-12900k-{4,2}`,
    pimpleFoam under fair timing in the same records; controls and np 8 `v9a2-ctl-np8-lab-12900k-{4,2}`.
  - **Previous headline: v8, 9.13× (d1) and 9.22× (lab-4) vs fair timing** (`scorecard-v8-ofhyg`, Aniruddh ~04:15 UTC 14 Dec), still
    CLAIMABLE and replicated. Its formula: $\frac{957\ \mathrm{ns}}{49.9\ \mathrm{ns}} \cdot \frac{1}{2.40} \cdot \frac{0.2287}{0.2} = 19.2 \times 0.417 \times 1.143 = 9.13$
    (lab-4: 19.3 × 0.417 × 1.143 = 9.22). It is the same evidence as the v8 card vs stock tutorial timing (below), with pimpleFoam's
    series re-timed under fair timing (paired fair/stock 0.954 and 0.953; `item1-ofhyg-retime-d1`, `-m4`).

  **Baseline ladder** (ADR-0004 rule 2: a claim names its baseline and links both stock and tuned). x16, np 4. Machines: v9 lab-4 /
  lab-2; v8 and v7 d1 / lab-4. Every card is CLAIMABLE and replicated. **v9 has only the fair-timing card.** There is no v9 card against
  stock timing and no v9 tuned comparison. The stock and tuned rows below were **measured with v8 (and v7)** and are not scaled to v9.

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
  - So the primary "tuned" row changes only the decomposition: D\* = (2 1 2) at np 4, (1 1 2) at np 2. Its x16 point is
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
  1. **Refinement is clean:** on the v9 card every error falls under refinement, including $u'^+$ (−0.0077; $k\sigma$ 0.0248). v8's card
     showed the same ($u'^+$ −0.0189, tol 0.0275, on its confirmation realisation; O-020's three D1 selection runs pooled −0.0036). That is
     the reason for D1 over v7's C1 (below).
  2. **v9 passed on its second attempt, with a fixed timing procedure.**
     - Attempt 1 (`scorecard-v9-d1-levers-ofhyg`) was timed on lab-4 and lab-2 (d1 was under its board-sensor thermal STOP; lab-2 replaced
       it before any timing result). It passed every gate and its replication line (1 %), but two timing points failed the 5 % spread rule:
       lab-4 stock np 4 at 11.5 %, after the one re-time allowed by a rule fixed before the run; and lab-2 x4 np 1 at 5.5 %. It is **NOT
       CLAIMABLE as measured** and stays registered. Its ratio appears only in item 3, labelled not claimable.
     - Aniruddh then overrode the pre-registered no-retry rule (about 07:05 UTC on 14 Dec; final attempt): diagnose first, then re-time
       every series of both codes on both machines with the fix.
     - Phase A diagnosed the two failures and picked the fixes (§9 item 9): address-space randomisation off (`setarch -R`) and a 60 s
       pre-burn on the run's cores before every repeat. Its decision rule was amended once, by orch, before its results were read
       (disclosed on the card).
     - Phase B re-timed every point with those fixes, applied identically to both codes. It was pre-registered with a prediction before any
       run. All 36 points are within 5 %, and the controls are −0.14 % on both machines. The prediction hit 14 of 15 items, including
       the headline band on both machines.
     - The card names every disclosure Aniruddh listed: attempt 1, the override, Phase A with its rule amendment, the fixes, the
       prediction, d1, the 483/484 parse failure, the re-time and the np 8 curves.
  3. **The step from v8 is the levers, not the procedure.** On lab-4, v8 measured 9.22×; v9's attempt 1 measured 11.17× under the old
     procedure (not claimable); attempt 2 measured 11.29×. So the levers give about +21 % and the procedure change about +1 % (lab-2:
     11.07 → 11.28, +1.9 %). Under the new procedure pimpleFoam ran 1–4 % slower at every size; ours at x16 np 4 ran 1.2 % slower on lab-4
     and 0.2 % faster on lab-2.
  4. **Procedure caveats:**
     - Randomisation: with it off, lab-4 still had single slow repeats at an unchanged clock (≤ 5 %), so it is not shown to be the cause.
     - Pre-burn: it gives a reproducible warm start, not the 65 W steady state.
     - Setup gap: pimpleFoam's case setup (blockMesh, decomposePar) runs after the burn and lets its power budget partly refill. That
       favours pimpleFoam.
     - np 8: the np 8 curve points stay noisy (5.9–21.8 %) and are not on the card.
  5. **The levers' default:** A-046, A-050 and A-051 were opt-in keys when the card was measured, set on in every ours run of it.
     Since 16 Dec they are main's default (Aniruddh's decision, A-071, #213); each key stays, and `=false` restores the previous path.
     On main, the new defaults are bitwise main with the three keys set (`a071-defaults-bitwise-host6`). A-049 (`momentum.reciprocal`)
     is main's default (#175).
  6. **One desktop model, np ≤ 4:** two i9-12900K machines. Nothing here is measured at scale. The at-scale numbers are PROJECTED with an
     ASSUMED network (§5), and they are not re-derived for v9.
  7. **Tutorial numerics:** OpenFOAM keeps the tutorial's discretisation and solver settings in the fair row. There is no v9 card against
     stock timing or tuned OpenFOAM (the ladder above).

  **v8 (the previous headline) disclosures**, kept as they were:
  1. **Refinement is clean:** under refinement every error falls, including $u'^+$ (−0.0189, tol 0.0275, on the confirmation realisation;
     O-020's three D1 selection runs pooled −0.0036). That is the reason for D1 over v7's C1 (below).
  2. **d1 thermal WARNs:**
     - 6 on the card, on d1's series only; d1's package throttle count rose inside its series (+12,568 events on ours' series; the v8-vs-stock bullet below).
     - Throttling slows the series it hits. lab-4 has no warnings, and its 9.22× agrees with d1's 9.13× within 1 %.
  3. **The x16 prediction missed:**
     - pre-registered 10.68× / 11.05× vs stock (±10 %); measured 9.58× / 9.66× vs stock, missed on the slow side (the v8-vs-stock bullet below);
     - cause: A-049's step factor does not carry to x16 np 4, where `momentum` is DRAM-bound (`a046-momentum-roofline`).
  4. **One desktop model, np ≤ 4:** two i9-12900K machines. Nothing here is measured at scale. The at-scale numbers are PROJECTED with an
     ASSUMED network (§5).
  5. **`momentum.reciprocal` (A-049) is on** in every ours run of the card. It is rounding-level, and the card's gates ran with it on. PR #175
     makes it main's default, so main is what v8 measures.
  6. **Tutorial numerics:** OpenFOAM keeps the tutorial's discretisation and solver settings in the stock and fair rows. The tuned rows are
     the pre-registered changes above.
- **Earlier result, v7: 15.39× and 15.93× vs stock tutorial OpenFOAM** (14.67× / 15.20× vs fair timing, `scorecard-v7-ofhyg`), replicated on 2 identical desktops (same model) (scorecard v7, `scorecard-v7-a036`, §7).
  - At x16 on 4 cores, ours costs 15.39× (first desktop) and 15.93× (second) less per eddy turnover than pimpleFoam at matched
    accuracy (3 % apart). Every one of the 18 points is above 7× (stock 7.0–8.6×, x4 8.5–13.1×, x16 9.8–15.9×).
  - **How the number is made** (x16, 4 cores, measured; $c$ = time per step ÷ cells):
    $$S = \frac{c_\mathrm{OF}}{c_\mathrm{ours}} \cdot \frac{N_\mathrm{OF}}{N_\mathrm{ours}} \cdot \frac{\Delta t_\mathrm{ours}}{\Delta t_\mathrm{OF}}
    = \frac{1003\ \mathrm{ns}}{57.8\ \mathrm{ns}} \cdot \frac{1}{1.60} \cdot \frac{0.2839}{0.2} = 17.4 \times 0.625 \times 1.420 = 15.39$$
    On the second desktop: 18.0 × 0.625 × 1.420 = 15.93.
  - **What changed from v6 (1.72×): mostly the mesh, not new code.** Ours now runs on 40×50×48 per box, 1.60× pimpleFoam's cells
    instead of 6.84× (O-019, A-036; the cell-ratio bullet below). The jump from v6, ×8.95, has three factors:
    - fewer cells, ×4.28;
    - a larger stable time step on the coarser mesh, ×1.62;
    - a cheaper cell-step on the smaller blocks, ×1.29.
  - **Accuracy:** every gate was rerun on 40×50×48 with the face statistic. The card uses an independent confirmation realisation,
    `a036-c1-confirmation-noise029`; the selection realisation also passes. The binding quantity is $w'^+$, 0.106 against a bar of
    0.145. Refinement: passes B.3b in 4 of 5 independent realisations (R1, R2, R4, R5 pass; R3 fails; R4–R5 were run after R3's result); urms+ worsens under refinement in all five, by +0.011 pooled (+0.002 to +0.016; face statistic), which exceeds the between-realisation noise of the mean (2σ ≈ 0.006); records `a042-fused-reductions-gates` (R3), `c1-r4-r5-realisations` (R4, R5). R3, the A-042 gate run (`a042-fused-reductions-gates`, a rounding-level change,
    so an independent realisation), fails B.3b(a) on $u'^+$: +0.0148 > $k\sigma_\text{comb}$ 0.0121. Under the spec's estimator v7 stays
    CLAIMABLE (pre-registered on R2; R1 passes); the refined $u'^+$ is 0.0668 on the v7 card (R2) and 0.0749 in R1, against the bar 0.189. The worsening itself is real; O-020
    tested finer scorecard meshes against it: 60×50×48 removes it (pooled −0.0036), 50×50×48 reduces it (+0.0050)
    (`o020-finer-scorecard-mesh`). The candidate card on 60×50×48 is below.
  - **Disclosed in the card:**
    - The first build (`scorecard-v7-a036-r0`) failed one spread point on the first desktop (5.7 % > 5 %) while its CPU was
      thermally throttling. One re-time of that size had its outcome rule fixed beforehand and passed (spread ≤ 2.2 %,
      `a036-v7-retime-d1-lab-12900k`).
    - The pre-registered prediction, 11.9× / 12.2×, missed by 23–24 % on the fast side. About three quarters of the miss is the
      pressure solve on the new mesh; about a fifth is a known change (A-034) that the prediction left out.
    - The smallest runs last about 9 s.
  - **Scope:** two desktops, at most 4 cores. The at-scale projection (§5) was computed on this mesh, before the headline mesh was chosen.
  - The six replicated or single-machine CLAIMABLE scorecards are in the table below.
- **v8 vs stock tutorial timing: 9.58× and 9.66×** (scorecard v8, `scorecard-v8-candidate-d1-recip`; the headline mesh, and the evidence behind the previous headline).
  - Ours on 60×50×48 per box (cell ratio 2.40) with A-049's opt-in `momentum.reciprocal` on (#151: no divisions in the momentum
    stencils, step −22.3 % at C1 np 4, `a049-division-free-momentum`; main's default from #175). It was scored on #152 (box_cells only,
    no threshold) before its merge; v8's fair-timing card re-scores it on main's spec.
  - Every gate passes on a fresh confirmation realisation, and **every error falls under refinement**: $u'^+$ by −0.0189, so the
    refinement disclosure above does not apply to it.
  - $S = 20.1 \cdot \frac{1}{2.40} \cdot \frac{0.2287}{0.2} = 9.58$ (first desktop): cost per cell-step 12–14 % below v7's, but 1.5× more cells than v7 and a
    19 % smaller Δt.
  - The pre-registered 10.7× / 11.1× (±10 %) missed on the slow side: A-049's gain is smaller at x16 on 4 cores, where the momentum
    kernel is still 35 % of the step. A roofline of the registered timers explains it (`a046-momentum-roofline`): with the divisions
    gone the kernel is memory-bandwidth-bound there (84–96 % of the desktop's measured triad), so removing flops saves less.
  - The smallest size was re-timed once (both desktops), under a rule fixed before it ran, after three of its points failed the spread
    rule with ~5 s runs.
  - **Thermal WARNs on the first desktop (disclosed with the number):** 3 WARNs, all on d1's ours series. The package throttle count rose
    inside each one: stock +7900, x4 +311, x16 +4357, i.e. **+12,568 events**. The 1-minute thermal log peaked at 93 °C (x4/x16) and
    100 °C (stock re-time). Throttling slows ours, so it biases d1's ratio down. The second desktop had no new events, and the two agree
    within 1 %.
  - Verified by orch. The comparison Aniruddh decided on (14 Dec; vs stock tutorial timing):

  | mesh (vs stock tutorial timing) | x16 np 4 (d1 / lab-4) | cell ratio | refinement (B.3b, face statistic) | record |
  |---|---|---|---|---|
  | **v7 / C1** (40×50×48), the headline until 14 Dec | 15.39× / 15.93× | 1.60 | passes in 4 of 5 realisations; $u'^+$ worsens in all five (+0.011 pooled) | `scorecard-v7-a036` |
  | **v8 / D1 + reciprocals** (60×50×48, A-049 on), the headline mesh since 14 Dec | 9.58× / 9.66× | 2.40 | clean on the 3 selection runs (3/3, pooled $u'^+$ −0.0036) and on the confirmation run ($u'^+$ −0.0189) | `scorecard-v8-candidate-d1-recip` |
- **Before v7, on the 60×76×90 mesh: 1.72× and 1.76× vs stock tutorial OpenFOAM** (scorecard v6, `scorecard-v6-a033`, §7).
  - At x16 on 4 cores, ours costs 1.72× (first desktop) and 1.76× (second) less per eddy turnover than pimpleFoam at matched
    accuracy (2 % apart). Scorecard v5 had 1.51× and 1.54×, and v4 1.43× on both.
  - It runs with the multigrid pressure solve built for scale, in FP32 cycles, with the vectorised momentum kernel and fewer passes over
    memory.
  - The CLAIMABLE scorecards side by side (x16, 4 cores, cost per eddy turnover, stock tutorial pimpleFoam ÷ ours; ADR-0007):

    | scorecard | pressure solve and changes | machines | x16 np 1 / 2 / 4 | headline |
    |---|---|---|---|---|
    | v2 (`scorecard-v2-o014`) | FFT (all-to-all transposes) | 1 (d1), NOT REPLICATED | 0.85 / 1.05 / 1.26× | 1.26× |
    | v3 (`scorecard-v3-a014`) | multigrid, FP64, 2 fixed V(2,1) cycles (ADR-0009) | 1 (d1), NOT REPLICATED | 0.81 / 0.93 / 0.96× | 0.96× (a 4 % slowdown) |
    | v4 (`scorecard-v4-a025`) | multigrid, FP32 cycles (amendment 2) + vectorised momentum (A-005) | 2 identical desktops (same model), 1 % apart | 1.22 / 1.42 / 1.43× (d1) | 1.43× |
    | v5 (`scorecard-v5-a029`) | v4 + fused FP32-cycle outer loop (A-026) + block chooser (A-028) | 2 identical desktops (same model), 2 % apart | 1.25 / 1.47 / 1.51× (d1) | 1.51× / 1.54× |
    | v6 (`scorecard-v6-a033`) | v5 + smoother sweep pair in one pass (A-030) + row-by-row restriction (A-031) + projection in fewer passes (A-032) | 2 identical desktops (same model), 2 % apart | 1.32 / 1.61 / 1.72× (d1) | 1.72× / 1.76× |
    | **v7 (`scorecard-v7-a036`)** | **v6 + WALE under `omp simd` (A-034); MESH 40×50×48 (cell ratio 1.60, was 6.84), all gates rerun** | **2 identical desktops (same model), 3 % apart** | **10.18 / 13.18 / 15.39×** (d1) | **15.39× / 15.93×** |

    v3 to v6 use the same meshes, windows, restarts and pimpleFoam timings as v2. v7 changes ours' mesh and reruns every gate; its
    pimpleFoam timings are v6's, re-checked within 0.41 %. v4 adds pimpleFoam re-timed on the second desktop;
    v5 and v6 re-check it at x16 on 4 cores, within 0.33 %. At the smallest size ours stays below 1× (v6: 0.78–0.95×; §7).
- **Measured, single machine: 1.26× vs stock tutorial OpenFOAM (scorecard v2, FFT).** On one lab desktop (i9-12900K), at the largest problem size (x16) on 4 cores, ours costs
  1.26× less per eddy turnover than pimpleFoam, at matched accuracy. Scorecard v2 says **CLAIMABLE [NOT REPLICATED: 1 machine]**
  (`scorecard-v2-o014`, §4.1).
- **PROJECTED, network ASSUMED, node size ASSUMED (O-002 open), on the headline's mesh and configuration (D1 with v9's levers), vs
  fair-timing OpenFOAM: ours stays well above pimpleFoam at every projected core count** (`o017-layout-projection-v11b`, A-072, 16 Dec;
  §5): strong 9.7× at $10^3$ ranks and 4.3× / 5.1× at $10^5$ / $10^6$, weak 8.6×, flat. Decision B passes, strong and weak, including
  a sensitivity for multigrid bytes the model under-counts. It is 18–23 % below v11 on v7's mesh, about the card's own change from v7
  to v9 (×0.77): v9 is faster per step, but D1 has 1.5× the cells per box and a 19 % smaller time step.
- **PROJECTED, network ASSUMED, node size ASSUMED (O-002 open), vs stock tutorial OpenFOAM, on scorecard v7's mesh and its calibration:
  ours stays well above pimpleFoam at every projected core count** (`o017-layout-projection-v11`, accepted by orch 2026-12-14; v10 and
  v9 kept alongside; §5). It is not re-derived for the headline: its calibration is v10's (lab-2 job 385 on main d5b3e50, v7's mesh,
  `o017-v10-calib-lab-12900k-2`), not from v8's or v9's card, so v9's levers are not in it. The re-projection on the headline mesh (D1)
  with v9's configuration is v11b (the bullet above).
  - **Strong scaling** (10⁹ pimpleFoam cells): 13.0× at $10^3$ ranks, falling to 5.4× / 6.2× at $10^5$ / $10^6$ (v10: 12.7×,
    4.7× / 5.2×; v9: 12.5×, 4.4× / 4.8×).
  - **Weak scaling** (4 boxes per rank): 11.6×, flat (v10: 11.0×; v9: 10.7×).
  - **What v11 changes:** the model's multigrid terms for ours, after the external review: messages and bytes from the hierarchy the
    solver actually builds, on the busiest rank; its collectives counted once; and A-054's FP64 levels charged. v11 was pre-registered,
    and every primary prediction hit. How the coarse levels' bytes share a node's bandwidth is the one modelling choice. Charging them
    in full (the sensitivity row) gives 4.5× / 5.3× strong at $10^5$ / $10^6$ and 11.3× weak.
  - **What v10 credited:** only A-039 stage 1 (fewer multigrid messages, measured with mpicount). **Node placement (A-038, −71 %
    off-node messages) is NOT credited** in any version: the model has no on-node fraction that applies to both codes. Compute-only,
    v10 gives 15.1×.
  - **v9's compute-only 15.3×; the rest of the gap to the measured 15.4× is the assumed network.** At the weak block, each code's projected
    compute matches its measured desktop step within 3 %. The network is 37 % of ours' projected step against 11 % of pimpleFoam's,
    because ours computes 11× faster, so the same network costs it a larger share.
  - **Under stress (v9):** with ours' latency exposure doubled (2.0), strong is 3.15× at $10^6$.
  - **Decision B** ($R(10^6) \ge 1$ and $R(10^6)/R(10^5) \ge 0.85$, weak and strong): **passes in v11** (strong 6.21 and
    6.21/5.42 = 1.15; weak 11.57 and 0.99; injection network) and in the raw-bytes sensitivity. It also passed in v9 and v10 on both
    networks. The bisection network charges only all-to-all traffic, so for these halo-only codes it is not independent evidence; v11
    reports injection only.
  - **pimpleFoam's collectives grow with $p$ in measurement** (Allreduce per step 417 → 878 from 4 to 64 ranks, `a055-k0p-m2`). v11
    keeps them fixed, which is generous to pimpleFoam. Extrapolating the growth puts ours further ahead (strong 25.7× and 112× at
    $10^6$ under two fits; extrapolations).
  - **ITEM 3 is closed** (external review; `item3-fp32-coarse-shift-probe`): without A-054 the mixed multigrid would not converge at
    the weak problem's $10^5$–$10^6$ coarse spacing. A-054 (merged) runs those levels in FP64 and restores FP64's residual on the probe
    (1.000×, `a054v2-check-d1`), bitwise on the scorecard meshes. v11 charges those levels.
  - The model, pimpleFoam's calibration and the network are v8c's. Ours is re-calibrated on blocks of the new mesh spacing (lab-2,
    `o017-v9-calib-lab-12900k-2`), and the calibration is 1–12 % conservative against v7's own timing records.
- **Earlier, PROJECTED (vs stock tutorial OpenFOAM) on the 60×76×90 mesh of scorecards v2–v6 (it does not describe v7): with the FFT pressure solve of scorecard v2, ours is slower than pimpleFoam at target scale. With
  the multigrid pressure solve (ADR-0009, built since), it is not, and the ratio stays flat with the core count** (§7).
  - Multigrid (`o017-layout-projection-v8c`). Ours is calibrated on the multigrid runs themselves, on the build of scorecard v4, on blocks of the shape
    a run sized for the hierarchy has, and with the multigrid's own measured latency exposure:
    - with FP32 multigrid cycles (the default; scorecard v4): weak **1.36× / 1.37× / 1.37×** at $10^3$ / $10^5$ / $10^6$ cores (flat);
      strong **1.41× / 1.06× / 1.14× / 1.84×** at $10^3$ / $10^4$ / $10^5$ / $10^6$. So ours is above pimpleFoam at every projected core
      count; the smallest margin is 1.06× at $10^4$ (1.17× against a pimpleFoam point measured at that core count's cells per rank). The
      solver's automatic process grid picks those blocks (A-028, with a test on the target meshes). pimpleFoam's side has 3 measured
      sizes against ours' 10;
    - all FP64: weak 1.08–1.09×. Out of cache the FP64 multigrid is limited by memory bandwidth, so FP32 cycles give the margin.
    - **Aniruddh's target as a rule (decision B, 13 December; ADR-0009 amendment 3):** $R(10^6) \ge 1$ and $R(10^6)/R(10^5) \ge 0.85$,
      with $R$ = pimpleFoam ÷ ours, on both an injection-bound and a bisection-bound network, for weak and strong scaling. **All 8 cells
      pass** for FP32 cycles and for FP64 (`o017-v8c-decisionB-networks`). For example, FP32 cycles: $R(10^6)$ 1.84 strong and 1.37
      weak, last-decade ratios 1.62 and 1.00. The two networks give the same numbers because neither code has an all-to-all on this
      route; on the FFT layout the bisection network cuts weak $R(10^6)$ from 0.28 to 0.15.
    - These are projections, not speedup claims. They rest on costs measured on one desktop and an assumed network. Earlier
      projections (v4–v7) used a cost model that missed part of the multigrid layout's compute, and were 10–40 % optimistic in it (§7).
  - FFT, as in scorecard v2: 0.77× / 0.44× / 0.31× (strong) and 0.70× / 0.59× / 0.45× (weak) at $10^3$ / $10^4$ / $10^5$ cores.
  - Why: the 12 all-to-alls per step move the whole field. Ours is network-bandwidth-bound from $10^4$ ranks in strong scaling, and
    at every scale in weak scaling. pimpleFoam stays compute-bound (§5).
  - **Sensitivity to the network assumption.** With twice the assumed node bandwidth (25 instead of 12.5 GB/s), the projection is
    0.97× / 0.59× / 0.40× (strong) and 0.90× / 0.79× / 0.63× (weak) (`scorecard-v2-sens-bw2x`). The deficit narrows but stays: it
    is not an artefact of the assumption.

**Why the measured speedup was modest up to v6** (and what changed in v7).
- Per cell and time step, ours is 6.7× (1 core) to 9.9× (4 cores) cheaper than pimpleFoam at x16 (`scorecard-v2-o014`).
- But the scorecard mesh has 6.84× pimpleFoam's cells per box (60×76×90 against 40×50×30), and our time step is 1.15× smaller
  (0.174 against 0.2). So on 1 core ours comes out at about 0.85×; the 1.26× on 4 cores comes from pimpleFoam scaling worse on this
  desktop.
- The cheaper 40×50×60 mesh passes the accuracy bar (7.41× at x16 on 4 cores on the same desktop, `crosscheck-x16-o014`), but it
  fails refinement gate B.3b. The next mesh that passes costs about 5.3× more (cells × time step).
- **Gate B.3b on pimpleFoam (answered since).** pimpleFoam passes B.3b on both of its refinement pairs (A-011: `a011-of-60x76x45`, `a011-of-40x50x60`, `a011-of-60x76x90`).
  Its run-to-run spread in $U^+$ is larger than the window-halves σ suggests (`a011-of-60x76x90-np6`), which matters for reading
  small $U^+$ differences (§7).
- **The cell ratio, revisited (13 December; `cell-ratio.md`).** O-019 found that our variance statistic averaged $u$ and $w$ to cell
  centres. That is a two-point filter, and it removed up to half of $\langle w'w'\rangle$ near the wall on coarse meshes.
  - **Disclosure:** new cards therefore report each normal stress at its component's own faces. Aniruddh decided this after O-019's
    finding and before any run that it judged. The centre statistic is always reported beside it. Scorecards v2–v6 stay as published,
    under the centre statistic.
  - **Result:** with that statistic, a pre-registered coarser mesh, 40×50×48 (1.60× pimpleFoam's cells instead of 6.84×), passes every
    gate: the bar, refinement (a)+(b) and the 590 hold-out (`a036-cell-ratio-candidates-lab-12900k-2`). Its refinement margin on $u'^+$
    is thin: 0.0004 of a 0.0166 tolerance. The other candidate, 40×50×40, fails refinement on $U^+$, as predicted.
  - **Confirmed on an independent realisation.** The runs are deterministic, so re-running them is no test. One further realisation
    (initial-noise amplitude `run.noise` 0.29 instead of 0.3), drawn once under a rule fixed beforehand, passed every gate again
    (`a036-c1-confirmation-noise029`); its refinement change in $u'^+$ was +0.013, against +0.016 in the first. The probability we had
    put on it passing was about 0.4. Scorecard v7 times 40×50×48 under its own pre-registration; both realisations are reported.
  - **Scorecard v7 is that pre-registered card:** CLAIMABLE, 15.39× / 15.93× (the earlier result above, §7).
- **B.3b stays as it is (decision A, Aniruddh, 13 December).** Dropping part (a) after seeing that pimpleFoam passes it and ours does not
  on 40×50×60 would move the goalposts, and v4/v5 are claimable without it. After this report, once an ensemble σ replaces the
  window-halves σ, 40×50×60 → 60×76×90 will be re-tested for both codes under the same rule.

1. **Accuracy.** We built a channel-specific LES solver (C++17, MPI; ~5600 lines in `solvers/channel395/src` on main @ 88c9bb35, ~4500
   without blank and comment lines). On the scorecard mesh of v2–v6 (60×76×90 per box; v7 used 40×50×48 and v8–v9 use D1, 60×50×48) it meets
   the accuracy bar for all five DNS profile quantities and $\mathrm{Re}_\tau$, with a statistical margin, over a 24.7-turnover
   window (`o009-ours-60x76x90-v1`). Its errors are 0.21–0.51 of pimpleFoam's. It also meets the bar on a held-out
   $\mathrm{Re}_\tau = 590$ case with nothing retuned (`o014-ours-590-g60`).
   - **Why not the cheaper 40×50×60 mesh.** It meets the bar too (`t017-z2-w24`), but it fails the refinement-consistency gate on
     $u'^+$. On a mesh 1.5× finer in every direction, the streamwise fluctuation error *grows* beyond $2\sigma$, while every other
     quantity improves.
   - The error sits mostly in the outer layer, where $u'$ is under-predicted, and refinement makes that worse. So the 40×50×60
     pass on $u'^+$ is not robust under refinement, which is exactly what that gate exists to catch (§4).
   - **60×76×90 passes the same gate** against 90×114×135 (`o014-ours-90x114x135`): every quantity improves or holds, and the $u'^+$
     error stops growing. So 40×50×60 is not mesh-converged and 60×76×90 is, to the gate's tolerance. It became the scorecard mesh
     (decided 12 December; it stayed so until v7), at about 5.3× our cost per turnover on 40×50×60 by cells × time step (5.5–5.9× measured at x16 on the
     lab desktop).
2. **The baseline.** The OpenFOAM baseline was scrutinised before being used:
   - pimpleFoam's 12 % low $\mathrm{Re}_\tau$ is a real property of its numerics on this mesh, not a set-up error;
   - its largest accurate time step is the stock 0.2.
3. **Performance** (scorecard v2, §4.1). Both codes run at three problem sizes on 1–4 cores of the lab desktop.
   - The 1.26× headline is the only clear win. On 1 core, and at the two smaller sizes, ours costs *more* per turnover (0.66–0.97×).
     x16 on 2 cores is 1.05×.
   - **The build cross-check passes.** The laptop and the desktop agree within 6 % on the old 40×50×60 configuration
     (`crosscheck-x16-o014`). That configuration is not claimable, because it fails the refinement gate.
4. **Communication.** It is measured, not guessed:
   - pimpleFoam does ~410 global reductions and ~2000–2400 messages per step;
   - ours does 4 reductions, 12 all-to-alls and 50 messages.
5. **Scale** (the at-scale projection; §5 and §7). Cutting the all-to-all traffic was tried first and could not close the gap: no
   combination of the cuts reaches 1 at scale. The layout study (O-017) then chose a halo-only multigrid pressure solve with no
   all-to-all (ADR-0009). It is built, it keeps the accuracy at 2 V-cycles per solve, and its solve costs 1.03× the FFT solve on
   5 cores of a desktop (FP64). With FP32 cycles and the vectorised momentum kernel, scorecard v4 measures 1.43× at x16 on 4 cores,
   replicated, scorecard v5 1.51× / 1.54×, and scorecard v6 1.72× / 1.76× (§7).
6. **The ask, for later.** Calibrating the projection needs cluster access (O-002), which is not being pursued for now (Aniruddh, 12 December).
   The measurements it would take are listed in §6.

## 2. The problem and the baseline
**The case.** LES of turbulent channel flow at $\mathrm{Re}_\tau = 395$, the openfoam.com v2606 tutorial `periodicPlaneChannel`
(pimpleFoam, WALE, 40×50×30 cells, $\Delta t = 0.2$).
- Correctness is judged against the Moser–Kim–Mansour DNS (ADR-0003).
- Cost is core-seconds per eddy turnover $\delta/u_\tau$ of simulated flow (ADR-0005), so a coarser mesh or a longer step counts
  only if accuracy holds.

**The baseline, scrutinised** (reports [baseline-accuracy.md](baseline-accuracy.md),
[openfoam-baseline-scrutiny.md](openfoam-baseline-scrutiny.md)):
- **$\mathrm{Re}_\tau$ is low but real.** pimpleFoam gives $\mathrm{Re}_\tau = 345.1$ against the DNS's 392.2. Set-up, statistics and
  the wall treatment were all ruled out.
  - The stock `Allrun` scrambles the initial field (`renumberMesh`), which costs a ~600-unit transient. We start from a consistent
    field instead (`o007-of-consistent`).
- **Its time step is already the largest accurate one.** $\Delta t$ 0.1, 0.2, 0.3 and 0.4 change its error monotonically, so the stock
  0.2 is its fair-best (A-009, `a009-of-dt03`, `a009-of-dt04`).
- **Its error table defines the accuracy bar.** For each quantity: $\varepsilon_q + 2\sigma_q \le \varepsilon_q^\mathrm{OF} + 0.01$,
  with $\sigma$ from the two halves of the averaging window (ADR-0007).

## 3. What we built (ADR-0006; design `docs/design/channel395-v0.md`)
- **Discretisation:** a staggered second-order finite-volume grid, graded in $y$, and an energy-conserving convection form.
- **Time integration:** RK3 with a pressure projection at every stage. The step is CFL-adaptive at a maximum CFL of 1.0 (A-006,
  A-007). That step is time-converged: halving it to CFL 0.5 moves no ADR-0003 error beyond the noise ($U^+$ 0.050 → 0.048,
  $\mathrm{Re}_\tau$ 399.7 → 399.1 on 60×76×90; record `o016-cfl05-m60x76x90`).
- **Pressure solve:** FFT in $x$ and $z$, tridiagonal in $y$, on x-pencils ($1 \times p_y \times p_z$), with 4 all-to-all transposes
  per solve.
- **SGS model:** WALE, as in the baseline. The flow rate is held constant, as in `meanVelocityForce`.
- **Tests:** a ctest suite of unit and MPI tests, bitwise restart (A-001), and a golden short-run regression test (O-003, PR #24).

## 4. Results (measured: laptops, and the lab desktop for the scorecard)
**Accuracy** ([v0-accuracy.md](v0-accuracy.md), T-017). Error against the DNS is $\varepsilon \pm \sigma$; the bar is
$\varepsilon + 2\sigma \le$ bar.

| run | $U^+$ | $u'^+$ | $v'^+$ | $w'^+$ | $-\overline{u'v'}^+$ | $\mathrm{Re}_\tau$ | verdict |
|---|---|---|---|---|---|---|---|
| bar | 0.115 | 0.189 | 0.196 | 0.145 | 0.082 | ±13.6 % | |
| pimpleFoam 40×50×30 (`o007-of-consistent`) | 0.105±0.002 | 0.179±0.009 | 0.186±0.017 | 0.135±0.016 | 0.072±0.011 | 345.1 | defines the bar |
| ours 40×50×30 (`t017-stock-cfl10`) | 0.025±0.003 | 0.082±0.006 | 0.152±0.006 | 0.202±0.007 | 0.026±0.005 | 389.9 | fails $w'$ only |
| **ours 40×50×60**, 24 turnovers (`t017-z2-w24`) | 0.058±0.001 | 0.065±0.004 | 0.068±0.006 | 0.071±0.005 | 0.020±0.008 | 402.7 | **pass** |
| **ours, 590 hold-out** (`o001-ours-590`) | 0.071±0.0005 | 0.096±0.006 | 0.042±0.002 | 0.068±0.007 | 0.030±0.004 | 631.1 / 587.2 | **pass** |
| **ours 60×76×90** (scorecard mesh), 24.7 turnovers (`o009-ours-60x76x90-v1`) | 0.050±0.002 | 0.091±0.009 | 0.043±0.003 | 0.058±0.008 | 0.015±0.006 | 399.7 | **pass** |
| **ours, 590 hold-out on the 60×76×90 policy** (`o014-ours-590-g60`, 90×114×135, 24.8 turnovers) | 0.048±0.0003 | 0.103±0.004 | 0.038±0.004 | 0.053±0.005 | 0.023±0.004 | 616.6 / 587.2 | **pass** |

- **The averaging window.** The spec minimum is 15 eddy turnovers (ADR-0003, PR #35). Because 15 was set after we had seen our 16.1, the
  scorecard run was extended to 24.1 turnovers (window fixed before the run). The errors agree with the 16-turnover run
  (`t017-z2-cfl10`) to within its $\sigma$, and the $\sigma$ values shrank.
- **$\mathrm{Re}_\tau$ in context.**
  - The tutorial's flow rate is 3.0 % below the 395 DNS's, so a perfect simulation of *this* case would reach about 382, an estimate
    interpolated between the DNS points.
  - Against that, ours is about +5 % on both 40×50×60 and 60×76×90 (402.7 and 399.7) and pimpleFoam about −10 % ([v0-accuracy.md](v0-accuracy.md)).
  - At the 590 hold-out, run at the DNS's own flow rate, ours is **+7.5 %** (631.1 vs 587.2), against +1.7 % at 395. It passes the
    13.6 % bar, but the error grew about 4×. With the 60×76×90 grid policy (90×114×135 at 590) it is **+5.0 %** (616.6), so part of
    the overshoot is resolution.
  - At fixed wall-unit resolution the friction overshoot grows with $\mathrm{Re}_\tau$. That is a resolution-policy or SGS signal,
    and a Phase-2 item.
- **Refinement consistency** (ADR-0007 gate B.3b, PR #26 merged): a mesh 1.5× finer in every direction (60×76×90) must not be
  significantly worse on any quantity.
  - Against the 16-turnover base it passed (`o009-ours-60x76x90`).
  - **Like-for-like it fails on $u'^+$** (`o009-ours-60x76x90-v1`: same build, same 24-turnover window, plan fixed before the run).

    | q | 40×50×60 | 60×76×90 | change | $2\sigma_\text{comb}$ |
    |---|---|---|---|---|
    | $U^+$ | 0.058 | 0.050 | −0.008 | 0.004 |
    | $u'^+$ | 0.065 | 0.091 | **+0.026** | 0.021 |
    | $v'^+$ | 0.068 | 0.043 | −0.026 | 0.013 |
    | $w'^+$ | 0.071 | 0.058 | −0.013 | 0.019 |
    | $-\overline{u'v'}^+$ | 0.020 | 0.015 | −0.005 | 0.020 |

  - **Where the error lives:** 70–80 % of the $u'^+$ error norm comes from the outer layer, $y^+ > 100$. There both meshes under-predict
    $u'$ (by 0.10 and 0.13 on average), and refinement lowers $u'$ at every height above $y^+ \approx 5$ instead of moving it towards the
    DNS. The near-wall peak (2.77 at $y^+$ 10.5, then 2.63 at 12.9; DNS 2.74 at 14.2) carries little weight in the norm.
  - So this is a non-monotone convergence of the outer-layer $u'$, not mainly a peak effect. Candidate causes, none tested:
    - the WALE length scale on anisotropic cells (`anisotropic-les-length-scale` on the shortlist);
    - the outer-layer resolution in $y$;
    - the second-order convection scheme.
  - The refined run itself passes the bar on every quantity.
  - Under the 16-turnover base the difference had been hidden by noise.
  - **One level finer, it converges** (`o014-ours-90x114x135`, plan fixed before the run): 60×76×90 against 90×114×135 passes on every
    quantity, and the refined run passes the bar.

    | q | 60×76×90 | 90×114×135 | change | $2\sigma_\text{comb}$ |
    |---|---|---|---|---|
    | $U^+$ | 0.050 | 0.021 | −0.029 | 0.005 |
    | $u'^+$ | 0.091 | 0.085 | −0.005 | 0.022 |
    | $v'^+$ | 0.043 | 0.030 | −0.013 | 0.010 |
    | $w'^+$ | 0.058 | 0.044 | −0.014 | 0.019 |
    | $-\overline{u'v'}^+$ | 0.015 | 0.011 | −0.004 | 0.016 |

    - The outer-layer under-prediction of $u'$ stays at about −0.12 to −0.13 instead of growing, and the near-wall peak moves to the
      DNS location (2.60 at $y^+$ 14.3; DNS 2.74 at 14.2). $\mathrm{Re}_\tau$ is 388.5 (DNS 392.24).
    - Reading of the three meshes: at 40×50×60 a near-wall over-prediction ($+0.15$ for $y^+ < 5$) partly offsets the outer-layer
      under-prediction, which makes its $u'^+$ error look smaller than it is. 40×50×60 is therefore not converged, and 60×76×90 is,
      to the gate's tolerance.
    - The remaining $u'^+$ error (about 9 %, mostly outer layer) is within the bar. It is a model or numerics property, not a
      resolution one: the candidate causes above are Phase-2 items.
    - Provenance: the spin-up ran on the laptop and the statistics on the lab desktop. The solver source is identical (no commits under
      `solvers/` between the two builds), and the record says so.
- **Hold-out with the same build** (`o001-ours-590-v1`): bitwise identical to `o001-ours-590`.

**Speed** ([v0-performance.md](v0-performance.md), T-018). Both codes run at three sizes (the stock box replicated 1×, 4×, 16×), on
1–4 pinned P-cores, 5 repeats each, each on the mesh its accuracy evidence used on 11 December (ours: 40×50×60, the scorecard mesh
until the refinement gate moved it to 60×76×90; the scorecard numbers are in §4.1). Cost is core-seconds per eddy turnover:

| size | ours np 1 / 2 / 4 | pimpleFoam np 1 / 2 / 4 |
|---|---|---|
| stock | 14.8 / 16.2 / 19.5 | 61.1 / 79.1 / 119.2 |
| ×4 | 61.7 / 74.2 / 99.6 | 277.2 / 399.2 / 636.8 |
| ×16 | 255.5 / 312.7 / 451.5 | 1221.9 / 1866.1 / 3157.9 |

**Records:** `perf-{ours,of}-{stock,x4,x16}-aniruddh-laptop`. The scorecard machine is the lab desktop (§4.1); it also re-times the x16
point of this table as the build cross-check. The laptop (i5-12450H) and the desktop (i9-12900K) are the same Intel generation (Alder
Lake), so neither says anything about a cluster: that is what the projection (§5) is for.

**Laptop scaling is not a cluster result.** Both codes are memory-bandwidth-bound on a laptop, so efficiency at 4 ranks reflects the
laptop's memory bandwidth, not communication.
- One core already draws 74 % of the 4-core STREAM-triad bandwidth: 23.4 of 31.5 GB/s, record `t008-triad`.
- So purely bandwidth-bound work can reach at most about 0.34 efficiency from 1 to 4 ranks.
- Run-to-run noise on an idle laptop, 10 repeats at x4 on 1 rank:
  - our median is stable to 0.6 % (stdev) and pimpleFoam's to 1.8 %;
  - a single slow repeat can still push the spread over the 5 % gate;
  - records `t008-noise-ours-x4` and `t008-noise-of-x4`.

**The lab desktop is limited by its cooling.** Ubuntu's `thermald` moves the package power limit every few seconds (56–80 W seen) to hold about 95 °C under load (`bench/machines/aniruddh-lab-12900k.md`). So per-core clocks fall as more cores are busy and as the package heats, which depresses strong-scaling efficiency there for both codes. The ratio of the two codes at equal np is fair only as far as both heat the package alike. Every desktop timing record ran with the whole machine idle and carries `clocks.txt`, the clock and temperature log of its window.

**Communication per step and rank** (4 ranks; `o004-mpi-profile`; start-up cancelled):

| | global reductions | point-to-point messages | all-to-alls | latency exposure (20 µs injected) |
|---|---|---|---|---|
| pimpleFoam | 387 / 406 / 414 (grows with size) | 1822–2379 | 0 | 1.00 (none hidden) |
| ours | 4 | 50 | 12 | 1.04 (none hidden) |

### 4.1 The scorecard: lab desktop, 60×76×90 (scorecard v2, CLAIMABLE [NOT REPLICATED]; vs stock tutorial OpenFOAM)
`python3 bench/score.py --manifest manifest.json` (record `scorecard-v2-o014`, which holds the card, the manifest and its builder).
- **Gates:** accuracy PASS | hold-out PASS | refinement PASS | perf + replication PASS.
- **Verdict: CLAIMABLE [NOT REPLICATED: 1 machine; quote it as single-machine].**
- **Machine:** `aniruddh-lab-12900k`, i9-12900K, pinned P-cores, the whole machine idle for every timed job.
- **Setup per code:** ours on 60×76×90 per box with `run.dims=mpi` (the A-003 sweep's policy for the series); pimpleFoam on its stock
  mesh with dt 0.2.

Time per step and speedup in cost per eddy turnover. Ours runs at dt 0.174, the mean CFL-limited step of the accuracy run, against
pimpleFoam's 0.2:

| size | np | ours ms/step | pimpleFoam ms/step | **speedup vs stock tutorial OpenFOAM** |
|---|---|---|---|---|
| stock | 1 / 2 / 4 | 93.6 / 51.2 / 31.4 | 71.1 / 41.7 / 29.3 | 0.66 / 0.71 / 0.81 |
| ×4 | 1 / 2 / 4 | 392.3 / 229.6 / 148.0 | 329.7 / 224.6 / 165.6 | 0.73 / 0.85 / 0.97 |
| ×16 | 1 / 2 / 4 | 1647.5 / 1002.9 / 662.7 | 1604.7 / 1210.0 / 963.2 | 0.85 / 1.05 / **1.26** |

- **Headline (single machine): 1.26× at x16 on 4 cores.** It is the only clear win. On 1 core and at the smaller sizes ours costs
  more per turnover.
- **Why it is narrow** (also in §1):
  - Per cell and step, ours is 6.7× cheaper at x16 on 1 core (0.25 µs against 1.67 µs) and 9.9× on 4 cores.
  - But the converged mesh has 6.84× pimpleFoam's cells per box, and our step is 1.15× smaller, so 1 core gives about 0.85×.
  - pimpleFoam scales worse on this desktop: efficiency from 1 to 4 cores at x16 is 0.42, ours 0.62. That is where the 1.26× comes
    from. On one desktop the likely causes are memory bandwidth and clocks (thermal context below), not the network.
  - Gate B.3b was not part of this card for pimpleFoam. It was answered later: pimpleFoam passes B.3b on both of its refinement pairs
    (A-011, §1).
- **Thermal context.** The desktop is cooling-limited: thermald moves the power limit, and the package runs at about 90–97 °C under
  load. Every record carries `clocks.txt`. Over the series the two codes ran at the same P-core clocks (4.26–4.39 GHz). In the final
  stock window pimpleFoam ran hotter (max 100 °C, 4.16 GHz) than ours (90 °C, 4.38 GHz), but its medians match two earlier attempts
  within 1 %.
- **Every stock attempt.** The stock size was timed three times; orch's rule (12 December) was one final re-time, used whatever it
  showed:
  1. Queue job 130, 105-step runs (3 s at 4 cores): pimpleFoam at 4 cores failed the 5 % spread gate (8.3 %,
     `perf-of-stock-attempt1-aniruddh-lab-12900k`). Ours passed (`perf-ours-stock-m60-attempt1-aniruddh-lab-12900k`).
  2. Job 132, re-run of pimpleFoam: 7.7 % (`perf-of-stock-attempt2-aniruddh-lab-12900k`). The medians agreed within 0.4 %. Cause: one
     slow repeat in runs shorter than thermald's power swings.
  3. Fix, PR #49: stock runs of both codes last at least about 10 s at 4 cores (410 and 420 steps); the gate is unchanged. Job 137 then
     re-timed both codes once, and both passed (spread at most 1.9 % and 2.7 %). Its records are the ones in the scorecard.

  The x4 and x16 records come from main 434e608, the stock ones from 647a824. The solver source is the same in both: the range touches
  only comments, a test and a README under `solvers/`.
- **Communication on the scorecard mesh** (16 `o014-comm-*-lab-12900k` records, 4 ranks, long minus short runs). The per-step plan
  matches the laptop table above:
  - ours 50 messages, 4 reductions, 12 all-to-alls;
  - pimpleFoam 1822–2379 messages and 387–414 collectives (growing with size).
  Measured latency exposure:
  - pimpleFoam 0.99;
  - ours 1.60. Above 1 means the injected delay cost more than its own length; this was not investigated. Latency is not what bounds
    ours at scale (§5).
- **Build cross-check** (`crosscheck-x16-o014`; reported, not a gate). It re-times the laptop's x16 point with the 11 December
  configuration (ours on 40×50×60). The ratio agrees between the two machines:
  - per-machine line `aniruddh-laptop: 6.95x, aniruddh-lab-12900k: 7.41x`;
  - disagreement line `PASS (2 machines, disagreement 6%, limit 25%)`;
  - within about 1 % at 1 and 2 cores.

  So the desktop shows no build or machine artefact. These 40×50×60 ratios are context, **not a claim**: that mesh fails the
  refinement gate. The laptop's ours build was from a dirty tree (258cdc3ca7-dirty), stated as-is.

## 5. Projection to $10^3$–$10^5$ cores (PROJECTED, network ASSUMED; vs stock tutorial OpenFOAM)
[scaling-model.md](scaling-model.md), T-019, `t019-projection`.

**On scorecard v7's mesh (40×50×48 boxes): projection v9** (`o017-layout-projection-v9`; absolute times `o017-v9-absolute`). It is
v8c's model with ours' box, ours' compute re-calibrated on sized blocks of the new spacing (`o017-v9-calib-lab-12900k-2`), v7's time
step, and ours' multigrid latency exposure 1.137 (re-measured on the new mesh at 1.108, `o017-v9-mg-exposure-lab-12900k-2`).

| PROJECTED cost ratio (pimpleFoam ÷ ours, per unit simulated time) | $10^3$ | $3\cdot10^3$ | $10^4$ | $3\cdot10^4$ | $10^5$ | $3\cdot10^5$ | $10^6$ cores |
|---|---|---|---|---|---|---|---|
| strong (10⁹ pimpleFoam cells) | 12.5× | 11.1× | 7.1× | 6.3× | 4.4× | 4.3× | 4.8× |
| weak (4 boxes per rank) | 10.7× | 10.7× | 10.7× | 10.7× | 10.6× | 10.6× | 10.6× |
| strong, ours' latency exposure 2.0 (stress) | 12.4× | 10.8× | 6.6× | 5.4× | 3.45× | 3.07× | 3.15× |

- **What bounds ours:**
  - compute up to $3\cdot10^3$ ranks;
  - network bandwidth (halos and multigrid messages) at $3\cdot10^4$–$10^5$;
  - message latency from $3\cdot10^5$: 7.3 ms of a 10.8 ms step at $10^6$.

  pimpleFoam is latency-bound from $10^5$, which is why the strong ratio recovers at $10^6$.
- **Why it is below the measured 15.4×:** the projected compute alone gives 15.3×, and the rest is the assumed network. This is the
  same efficiency-versus-time point as below: ours' step is so short that the network's share grows.
- **The next bottleneck at scale is the network** (§7), not compute.

**Projection v11b (primary for the headline; A-072)** (`o017-layout-projection-v11b`, 16 Dec; Aniruddh's decision of 16 Dec).
PROJECTED, network ASSUMED, node size ASSUMED (48 ranks per node); **vs fair-timing pimpleFoam**, the headline's baseline. It is v11.1
(v11 with batch D's model fixes) recalibrated on the headline: ours' compute timed on D1 blocks (60×50×48 box spacing) with v9's levers,
which are main's default since 16 Dec (lab-4, 5 rounds per block, 7 of 9 blocks within the spread rule); ours' time step 0.2298 (v9's);
D1's reference tilings; and the multigrid structure constants refitted on message counts from host6 (PR #215 put them in the spec).
It was pre-registered: the four point predictions fell in range, the strong curve's shape did not steepen as predicted (its
$10^6$ / $10^5$ ratio is 1.17, close to v11's 1.15–1.16), and two process predictions missed (the constants were refitted; three blocks needed a re-time).

| PROJECTED cost ratio, v11b (vs fair timing) | $10^3$ | $3\cdot10^3$ | $10^4$ | $3\cdot10^4$ | $10^5$ | $3\cdot10^5$ | $10^6$ cores |
|---|---|---|---|---|---|---|---|
| **strong (primary: node share)** | **9.66×** | **8.85×** | **6.17×** | **5.69×** | **4.33×** | **4.58×** | **5.06×** |
| **weak (primary)** | **8.59×** | **8.60×** | **8.60×** | **8.64×** | **8.60×** | **8.64×** | **8.60×** |
| strong, raw bytes (sensitivity) | 9.52× | 8.69× | 5.82× | 5.32× | 3.10× | 3.58× | 3.72× |
| strong, ours' multigrid bytes ×1.136 (sensitivity) | 9.52× | 8.66× | 5.97× | 5.46× | 4.16× | 4.43× | 4.94× |
| strong, vs stock tutorial timing | 10.11× | 9.25× | 6.41× | 5.86× | 4.40× | 4.61× | 5.07× |

- **Decision B passes** on every gated row, strong and weak (strong $R(10^6)/R(10^5)$ 1.17 primary, 1.15–1.20 on the others).
- **The multigrid bytes sensitivity:** on host6 at 64 ranks, ours' busiest rank sends 1.136× the multigrid bytes the refitted model
  charges, and the gap grows with the rank count, so the under-count at $10^5$–$10^6$ may be larger than the row assumes.
- **What bounds ours** is unchanged from v11: compute to $10^4$ ranks, bandwidth at $3\cdot10^4$–$10^5$, latency from $3\cdot10^5$
  (strong); compute throughout (weak).

**Projection v11 (primary for v7's mesh; A-055)** (`o017-layout-projection-v11`; model PR #177; accepted by orch 2026-12-14 05:09 UTC). PROJECTED,
network ASSUMED, node size ASSUMED (48 ranks per node); vs stock tutorial OpenFOAM. It is **based on v7's mesh (40×50×48) and its
calibration** (v10's inputs: lab-2 job 385 on main d5b3e50, `o017-v10-calib-lab-12900k-2`). It is not re-derived for the headline
(v9), whose levers are not in it; v11b (above) is.

v11 is v10 with the external review's three fixes to the model's multigrid terms for ours:
- messages and bytes come from the hierarchy the solver actually builds (replicated and tested against it), on the busiest rank,
  agglomeration included, with A-054's FP64 levels charged twice the bytes;
- the multigrid's own collectives are counted once;
- Decision B is reported on the injection network only, because in v10 the bisection row equalled it by construction.

It was pre-registered (`results/a055/prereg-v11.md`), and every primary prediction hit.

| PROJECTED cost ratio, v11 | $10^3$ | $3\cdot10^3$ | $10^4$ | $3\cdot10^4$ | $10^5$ | $3\cdot10^5$ | $10^6$ cores |
|---|---|---|---|---|---|---|---|
| **strong (primary: node share)** | **13.02×** | **11.87×** | **7.88×** | **7.40×** | **5.42×** | **5.78×** | **6.21×** |
| **weak (primary)** | **11.55×** | **11.62×** | **11.60×** | **11.70×** | **11.67×** | **11.68×** | **11.57×** |
| strong, raw bytes (sensitivity) | 12.92× | 11.63× | 7.52× | 7.10× | 4.47× | 4.56× | 5.27× |
| strong, vs fair-timing pimpleFoam | 12.44× | 11.37× | 7.59× | 7.19× | 5.34× | 5.74× | 6.20× |

- **The one modelling choice:** the bytes of coarse multigrid levels that run on a few ranks per node. Node share (primary) weights them by
  the share of a node's ranks still active; raw charges them in full. Raw depends on how the mesh tiles: on a 1024 × 1024 grid it would be
  lower than on the pre-registered tiling. The record discloses this, and three tiling implementations that were tried.
- **What bounds ours (strong):** compute to $10^4$ ranks, network bandwidth at $3\cdot10^4$–$10^5$, latency from $3\cdot10^5$. Weak
  stays compute-bound throughout.
- **Decision B:** PASS on the primary and on raw (strong $R(10^6)/R(10^5)$ 1.15 and 1.18; weak 0.99 and 0.98).
- **pimpleFoam's collectives are held fixed** at the 4-rank count, which is generous to it: measured, they double from 4 to 64 ranks
  (`a055-k0p-m2`).

**Projection v10 (kept alongside v11; primary for main until v11)** (`o017-layout-projection-v10`, calibration `o017-v10-calib-lab-12900k-2`; orch
accepted 2026-12-13 15:43 UTC). v9's model, unchanged; ours re-calibrated on main d5b3e50 (A-039 stage 1), and the multigrid halo term
scaled by the measured message and byte ratios (sends 7.12 of 8, bytes 6.92 of 8).

| PROJECTED cost ratio, v10 | $10^3$ | $3\cdot10^3$ | $10^4$ | $3\cdot10^4$ | $10^5$ | $3\cdot10^5$ | $10^6$ cores |
|---|---|---|---|---|---|---|---|
| strong | 12.73× | 11.45× | 7.38× | 6.73× | 4.72× | 4.68× | 5.17× |
| weak | 11.04× | 11.05× | 11.03× | 11.03× | 11.00× | 10.99× | 10.99× |

- **Only A-039 stage 1 is credited** (strong +0.2 at $10^3$ to +0.4 at $10^6$, weak +0.35 over v9). **A-038 (node placement) is not**,
  because the model has no on-node fraction that applies to both codes. That input is open, protected model work, after O-002.
- Against mpicount the model over-counts ours' multigrid messages 1.1–2.5× and bytes 1.07–1.34×, so it is conservative.
- **Opt-in options** (merged, off by default): fused reductions (A-042) +0.1 % weak, +1–2 % strong at $10^5$–$10^6$; 2-deep multigrid
  ghosts (A-041) −3.4 % weak, a gain only at $3\cdot10^5$ / $10^6$ (+4.7 % / +8.9 %), where ours is latency-bound.

The rest of this section is the history on the old meshes.

**How it works.** The model takes each code's measured compute per cell and its measured communication. Communication comes from the
real subdomain geometry: our halo traffic reproduces the measured bytes exactly, OpenFOAM's within 1.6 %. Both codes solve the same
physical problem. The network is assumed: 2 µs per message, 12.5 GB/s and 48 cores per node.

![Projected step-time split](figures/scaling-model-split.png)

The table below is T-019's analysis, on the laptop calibration with ours on 40×50×60:

| | weak efficiency at $10^5$ (range over the network) | strong efficiency at $10^5$ | bound |
|---|---|---|---|
| pimpleFoam | 0.99 (0.94–0.99) | 0.74 (0.20–0.87) | compute; reductions at strong scale |
| ours, as built | 0.57 (0.49–0.66) | 0.21 (0.14–0.30) | network bandwidth |

**On the scorecard mesh: scorecard v2 §4** (`scorecard-v2-o014`). It is calibrated on the desktop records: compute from the perf
series, communication from the 16 `o014-comm` records on 60×76×90. Each code gets the cheapest valid process grid under the model.
- Strong scaling, 16 700 stock boxes:
  - pimpleFoam stays compute-bound to $10^4$ and turns latency-bound at $10^5$;
  - ours is bandwidth-bound from $10^4$, with efficiency 0.68 and 0.28 at $10^4$ and $10^5$.
- Weak scaling, 4 boxes per rank: ours is bandwidth-bound throughout, with efficiency 0.64 at $10^5$; pimpleFoam's is 0.99.

| PROJECTED cost ratio (pimpleFoam ÷ ours, per unit simulated time) | $10^3$ | $10^4$ | $10^5$ cores |
|---|---|---|---|
| strong | 0.77× | 0.44× | 0.31× |
| weak | 0.70× | 0.59× | 0.45× |
| strong, node bandwidth doubled to 25 GB/s | 0.97× | 0.59× | 0.40× |
| weak, node bandwidth doubled to 25 GB/s | 0.90× | 0.79× | 0.63× |

The doubled-bandwidth rows are a sensitivity check, computed by `bench/score.py` with a scratch copy of the spec
(`scorecard-v2-sens-bw2x`; the spec itself is unchanged). With twice the bandwidth ours is compute-bound up to $10^4$ ranks, but still
bandwidth-bound at $10^5$ and slower everywhere.

**As built, ours is projected to be slower than pimpleFoam on a cluster** (PROJECTED, network ASSUMED; the measured result at the time was the
single-machine 1.26× of §4.1).

- **What bounds ours.** It computes a cell-step in 0.46 µs (pimpleFoam: 5.1 µs) but moves 130–270 bytes per cell per step. About
  90 B of that is pressure transposes; the rest is halos of pencils that get thin at scale (the wall-normal 50 cells cap $p_y$).
- **What it means.** On the scorecard mesh the single-machine margin (1.26×) is already small. At scale it turns into a projected
  deficit unless the bytes per cell are cut. That is §7's agenda.
- **Efficiency is not time-to-solution.** A code several times cheaper per cell, on the same network, *must* show a lower parallel
  efficiency: the same communication is a larger share of a shorter step. The question for the cluster is whether ours is still
  faster at scale, not which code scales better.
  - The projection answers it with time per eddy turnover for each code. As built, the answer is no (table above).
- **Caveats.** Overlap, GAMG coarse levels and network contention are not modelled. The bias table is in the report, §6.

### 5.1 Scaling ideas implemented this week
Both target the bound above (bytes and messages at scale), not laptop time (CLAUDE.md rule 10). The default for each is decided by
its projection plus a correctness check; laptop or desktop timing is only a sanity check.

- **Process grid chosen by the communication model** (A-003, PR #40).
  - *Built:* `run.dims=auto`, the new default. At start-up the solver ranks every valid $1 \times p_y \times p_z$ grid by the
    per-rank communication model of §5 and takes the cheapest. Network constants are runtime config. Grids the pressure solver
    cannot run are refused with a message, and a `transpose` timer was added.
  - *Why:* `MPI_Dims_create` picks the most square grid and ignores the mesh. With 76 cells across the channel (60×76×90 per box),
    from $10^4$ ranks on its grid has $p_y > N_y$, so the solver **could not run at all**.
  - *PROJECTED effect* (`tools/procgrid_projection.py`, the model's mirror, which matches the solver's log exactly; strong problem of
    §5, 7740×76×11610 cells): where MPI's grid is valid ($10^3$ and 4096 ranks), `auto`'s grid needs about 3× less communication
    time per step. It prefers few ranks across $y$; with $p_y = 1$ the second transpose stays on the rank.
  - *Measured* (sanity sweep on the desktop, every valid grid at 4 and 8 ranks, `a003-sweep-lab-12900k`):
    - one node cannot separate the sensible grids: they lie within about 5 % of each other, which is the noise floor;
    - grids with $p_y$ = 8 or 16 cost 11–16 % more;
    - `auto`'s pick is 0.3–8.3 % from the fastest grid, MPI's 0.2–5.6 %, so the gain is a scale effect, as designed;
    - the transposes take 11–28 % of a step.

    The timing series used `run.dims=mpi`.
- **One pressure solve per time step instead of three** (O-016, PRs #56, #58; Le & Moin 1991). *Built* as a runtime option
  (`time.pressure_stages=last`). Rejected as the default at matched accuracy.
  - *Measured:* all-to-alls per step 12 → 4 (`o016-mpicount-*`); step time −22 to −33 % on an idle desktop (`o016-timers-*`).
  - *But:* at CFL 1 it shifts $\varepsilon_{U^+}$ by a time-splitting error: −0.021, 2.6 times the $2\sigma_\text{comb}$ tolerance. It matches the three-solve scheme only at CFL ≲ 0.6
    (`o016-cfl-scan-m60x76x90`).
  - *Net, per simulated time:* 12–30 % slower on the desktop; within ±12 % at $10^3$–$10^5$ ranks (PROJECTED). It pays only where
    something else already caps the step at CFL ≲ 0.6.
- **FP32 payloads in the pressure transposes** (O-015): not started, and blocked: Aniruddh froze optimisation work on 14 December, and
  the headline path (v3 onward) uses the multigrid pressure solve, which has no transposes. It halves the transpose bytes, which are about 90 B of our 130–270 B per cell per step (T-019, 40×50×60).

## 6. What we need from the cluster (the ask; O-002)
Phase 2 needs an allocation on a multi-node CPU cluster: a few node-hours to calibrate, then runs on 1–64 nodes.
1. One full node: the compute cost per cell for both codes with every core busy, plus STREAM.
2. The network:
   - OSU latency, bandwidth, `Allreduce` and `Alltoall(v)` against core count and message size;
   - node injection bandwidth;
   - the bandwidth per rank when only some of a node's ranks send (OSU multi-pair bandwidth, 1 to all pairs per node). Ours' coarse
     multigrid levels run on a few ranks per node, so this number decides where the projection lands at $10^5$–$10^6$ cores
     (strong 4.6–7.1× at $10^6$ in the A-055 desk audit, `a055-mg-real-hierarchy-desk`);
   - ranks per node and topology.
3. Validation runs of both codes with `--mpicount` on 1–16 nodes, weak and strong. These check the projection point by point and
   replace every ASSUMED number.

**Update, 15–16 December: a 2-package node (`host6`, A-068).** Aniruddh added a shared server node with 2 Xeon Silver 4410T packages
(20 cores, AVX-512) for higher core counts. It covers part of item 1: one node, every core of both packages, and STREAM.
- **Triad bandwidth.** One core draws 14.7 GB/s, one package 45.4 GB/s and both packages 83.2 GB/s (`h6-triad-s0`,
  `h6-triad-2s`). Only 2 of its 8 DDR5 channels per package are populated, so its bandwidth per node is about a quarter of a fully
  populated node's. Its peak per core (6.4 GB/s with every core of a package busy) is close to that of a fully populated 56-core
  cluster socket (about 5.5 GB/s).
- **Scaling, np 1–16, both codes, v9's configuration and fair timing** (jobs 013 and 017, 09:43 UTC 15 Dec to 01:57 UTC 16 Dec;
  `scorecard-h6-v9keys-ofhyg-card-np1-16`, record `h6-scaling`). Pre-registered with orch, under Aniruddh's "accept and filter"
  rule: another user's service and sweeps share the node, and an unclean repeat is re-timed at most twice, then reported FAILED.
  - **The registered headline, x16 at 18 ranks, FAILED for both codes**, so the card as registered is NOT CLAIMABLE. Package 0,
    with 9 of the 18 ranks, throttled on its own heat (up to 99–100 °C in the re-time rounds), with no co-tenant involved.
  - **Aniruddh then limited the card to np 1, 2, 4, 8 and 16** (16 December). That scope was chosen after the np-18 failure and
    is disclosed on the card. On it, `score.py` says CLAIMABLE on a single machine: **9.38× at x16 np 16**. One point, OF x4
    np 16, FAILED and is disclosed.
  - The ratio grows with problem size: stock 4.8–7.1×, x4 8.4–8.5×, x16 9.4–11.2× over np 1–16. At the stock size it falls with
    np (7.12× → 4.82×): our small grid scales worse than pimpleFoam on this node (efficiency 0.26 against 0.38 at np 16). At x16
    the two codes scale alike (0.50 and 0.53 at np 16).
  - These runs carry no MPI traffic profile, so they do not feed the large-$p$ projection.
- It is not a cluster: one node, a 1 GbE link, and other users on it. So it does not replace the network measurements above.
  It is the only cluster node we may use for now, and multi-node access is not expected (Aniruddh, 15 Dec). Until that changes,
  behaviour across nodes stays model-only.

## 7. What we learned and what comes next
**Evaluation integrity** (ADR-0007), the gates that keep a speedup honest:
- a statistical margin on accuracy;
- a held-out Reynolds number;
- a check that nothing was retuned;
- refinement consistency;
- noise and repeat rules;
- two-machine replication (in Phase 1: one machine, labelled NOT REPLICATED, plus a build cross-check; ADR-0007 C.6 amendment);
- cost per unit simulated time.

A null test (pimpleFoam scored against itself, `o005-null-test`) shows that the harness is sound. It also shows that the accuracy
margin is stricter than parity: a code exactly as accurate as the baseline fails it.
- Decided (O-005, option a): the strict gate is kept. Passing needs errors smaller by about $2\sigma - 0.01$ per quantity, and ADR-0003
  now says so.
- The humans can overrule this.

**Technique catalogue.** `kb/` holds an OpenFOAM survey (its per-step algorithm, source map and MPI profile) and 20 technique cards. They are ranked for this problem at the target scale in
[`kb/shortlist.md`](../../kb/shortlist.md) (re-ranked with the T-019 fractions). The top of the list for Phase 2:
1. **CFL-limited time step** (done, measured): 1.5× fewer steps per eddy turnover at the same accuracy (A-006).
2. **Process-grid autotuning:** required at scale (MPI's default grid is invalid beyond $p_y = N_y$); 0–46 % by the model.
3. **Anisotropic LES length scale:** might let the stock mesh pass $w'$ and halve our cells.
4. **FP32 pressure transposes:** half the all-to-all bytes.
5. **Node-aware placement:** keep the $y$ communicator inside a node.
6. **Pressure once per RK step:** 8 of 12 all-to-alls per step.

**Next: cut the all-to-all traffic** (Aniruddh's choice, 12 December; cluster access is not being pursued for now).

**Update, 12 December (Aniruddh): a layout study comes first (O-017).** The cut options' projection shows that none of them brings the
current $x$-pencil layout up to pimpleFoam's cost at scale, so the study looks for a decomposition and pressure solve whose projection
is asymptotically at least 1. The candidates are $y$-pencils, 3D blocks with a distributed tridiagonal solve, a halo-only multigrid pressure solve and node-aware hybrids.
This is **PROJECTED only**. The cuts below follow where they apply to the chosen layout.

1. **Projection first, no code.** `bench/model` projects each option, and their combinations, for ours at $10^3$–$10^5$ ranks, strong
   and weak. The options:
   - pressure once per RK step, 12 → 4 all-to-alls (O-016);
   - FP32 transpose payloads, half the bytes (O-015);
   - a distributed PCR solve in $y$ that drops the $y$-transposes when $p_y > 1$ (A-004).
2. **Then build** in order of projected gain per effort.
3. **Then gate.** Each change is adopted only through its task's adoption rule, and a scorecard v3 re-runs accuracy, hold-out and
   refinement with the adopted settings.

Their effect is **PROJECTED only**, and no numbers are given here until that projection table exists. Desktop wall time will be
reported, but it is not the criterion (CLAUDE.md rule 10).

**Later:** cluster access, to calibrate the model (§6), and then a decision between CPU-only and a GPU-resident pencil solver on
measured cluster numbers.

**Update, 12 December, evening: O-017 decided (ADR-0009, accepted).** The study chose a halo-only multigrid pressure solve on a
$p_x \times 1 \times p_z$ decomposition. Measured on the 12900K desktops (A-012; merged as `poisson.solver=mg`, the default stays `fft`):
- **Accuracy:** one V(2,1) cycle per solve (`mg_tol` $10^{-1}$) keeps all five quantities within $2\sigma_\text{comb}$ of the FFT run
  and passes ADR-0003 (`a012-acc2-m60x76x90-lab-12900k`).
- **Divergence:** the end-of-step velocity is then not divergence-free to round-off. Over the full window $\max|\nabla\cdot U| \approx
  6\times10^{-3}\,U_b/\delta$ (median; largest $1.1\times10^{-2}$) and rms $2.9\times10^{-4}\,U_b/\delta$, bounded with no drift; the FFT
  is at round-off (`a012-div-m60x76x90-lab-12900k`).
- **Cost:** a solve costs 0.79–0.85 of the FFT solve (`a012-mg-round3-m60x76x90-lab-12900k-2`), and cycles per solve are flat with
  mesh size (`a012-mg-trend-lab-12900k-2`).
- **PROJECTED** (`o017-layout-projection-v3`, network ASSUMED): 1.37× pimpleFoam in weak scaling, flat to $10^6$ ranks; 1.13–2.75×
  strong. This is not a speedup claim. A scorecard with `mg` on every gate comes next.
- Pressure once per RK step (O-016) was rejected at matched accuracy. Multigrid on $p_x \times 1 \times p_z$ is built (A-013, #66);
  coarse-level agglomeration is next.

**Update, 13 December: the multigrid operating point, its cost, and scorecard v3.**
- **One cycle per solve borrows accuracy, so the operating point is 2 fixed V(2,1) cycles** (ADR-0009 amendment, #75).
  - Over 4 + 4 full-window runs, one cycle per solve moves $\mathrm{Re}_\tau$ by −1.1 and $\varepsilon_{\overline{uv}^+}$ by −0.0011
    toward the DNS (Welch $t$ −4.1; `a012-spread-m60x76x90`). Each run alone passed. Two cycles do not move them (every $|t| < 2$,
    `a012-spread-t2-m60x76x90`).
  - At 2 cycles the end-of-step divergence is 10× lower: median $\max|\nabla\cdot U| \approx 6.5\times10^{-4}\,U_b/\delta$.
- **Cost of the solve, $F$ = multigrid ÷ FFT solve time** (60×76×90, 5 cores of a lab desktop). Each lever below has a run record:

  | change | $F$ at 5 cores | verdict | record |
  |---|---|---|---|
  | 2 fixed cycles, as built | 1.32 | baseline | `a012-mg-round3-m60x76x90-lab-12900k-2` |
  | cycle shapes (A-017) | no shape reaches the residual at a lower $F$ | rejected | `a017-shapes-m60x76x90-lab-12900k-2` |
  | FP32 cycles, FP64 residual (A-016) | 1.23 (−5.6 %) | kept as an option | `a016-mixed-m60x76x90-lab-12900k-2` |
  | smoother data layout (A-018) | 0–13 % on one pass | rejected | `a018-smooth-layout-bench-lab-12900k` |
  | per-kernel timers (A-020) | found the grid transfers at 29 % of the solve; the interpolation loop did not vectorise | diagnostic | `a020-mg-kernels-lab-12900k-2` |
  | **vectorisable transfers (A-021)** | **1.09** (0.99 on 1 core); the time step is level with FFT's | adopted | `a021-mg-transfers-lab-12900k-2` |

  What is left at 5 cores: smoothing 36 %, ghost exchange 23 %, residual 13 %. Exchanging with both neighbours at once and skipping the
  exchange of a zero-filled level (A-023) took $F$ to 1.03 (`a023-mg-ghosts-lab-12900k-2`).
  - **Out of cache the picture changes.** At 1.64 M cells per core on 4 cores, the FP64 solve is memory-bandwidth-bound ($F$ 1.74).
    FP32 cycles from the FP64 residual (A-024) bring it to 1.06 (`o017-layout-projection-v7`) and leave the statistics unchanged
    (`a024-spread-mixed-lab-12900k-4`: three full-window runs against four FFT runs, every $|t| < 2$). ADR-0009 amendment 2 (#89,
    proposed) makes them the default.
- **Process grid** (A-019). Coarse multigrid levels that do not divide among the ranks are gathered onto fewer ranks (agglomeration).
  On a badly chosen grid the critical path of the hierarchy grows, and the solve stopped scaling on the desktop
  (`a019-v3oldgrids-lab-12900k`).
  - The solver now scores each grid by that critical path and chooses accordingly: at 4 cores the solve per step fell by 21–48 %
    (`a019-v3perf-lab-12900k-4`, against d1's old grids).
  - At $10^5$–$10^6$ ranks, a naive rank count costs 10–20 % (`o017-layout-projection-v5`). Hence a **sizing rule**: choose the mesh
    and the rank count so that each rank's $x$-$z$ block coarsens at least 3 times before agglomerating (blocks of $2^a$ cells per
    side). The solver warns at start-up when a run breaks it (A-022).
- **PROJECTED with these measured inputs** (network ASSUMED; `o017-layout-projection-v7`, sized runs). $F$ depends on the problem
  size per core and on how many cores share a node's memory bandwidth:

  | cells per core (mesh, cores) | $F$, FP64 | $F$, FP32 cycles |
  |---|---|---|
  | 82k (stock, 5) | 1.05 | 0.92 |
  | 410k (x4, 4) | 1.67 | 1.17 |
  | 1.64 M (x16, 4) | 1.74 | 1.06 |
  | 410k / 1.64 M / 6.6 M (1 core) | 0.99 / 0.89 / 0.90 | 0.86 / 0.72 / 0.68 |

  At the same 410k cells, $F$ is 0.99 on one busy core and 1.67 on four, because the FP64 multigrid is bandwidth-bound out of cache.
  The projection takes $F$ from the 4–5-core points (cores sharing bandwidth, as on a busy cluster node) at the nearest size:

  | cost ratio, pimpleFoam ÷ ours | $10^3$ | $10^4$ | $10^5$ | $10^6$ cores |
  |---|---|---|---|---|
  | weak, FP32 cycles (A-024) | 1.20 | 1.22 | 1.23 | 1.23 |
  | strong, FP32 cycles | 1.25 | 0.94 | 1.03 | 1.70 |
  | weak, FP64 | 1.03 | 1.06 | 1.06 | 1.07 |
  | strong, FP64 | 1.07 | 0.86 | 1.01 | 1.70 |

  The earlier v6 projection took $F$ = 1.09 from 82k cells everywhere: weak 1.19–1.22, strong 1.24 / 0.96 / 1.01 / 1.70.
  - **Superseded by v8** (`o017-layout-projection-v8`, below).
    - The model above charges the multigrid only through the solve's $F$.
    - Calibrating ours on the multigrid runs themselves, on 4 cores of a second desktop with the vectorised momentum kernel
      (`o017-v8-calib-lab-12900k-4`), shows that it misses 10 % (x16) to 40 % (stock) of the multigrid layout's compute: shorter $x$
      rows and $x$ halos.
    - So v4–v7 were optimistic by that layout effect. v8 calibrates ours directly:

  | cost ratio, pimpleFoam ÷ ours | $10^3$ | $10^4$ | $10^5$ | $10^6$ cores |
  |---|---|---|---|---|
  | weak, FP32 cycles (default; v8b = v8c) | 1.36 | 1.36 | 1.37 | 1.37 |
  | **strong, FP32 cycles (v8c, sized blocks)** | 1.41 | **1.06** | 1.14 | 1.84 |
  | strong, FP32 cycles (v8b, 4x1x1 blocks) | 1.41 | 0.96 | 1.01 | 1.80 |
  | weak, FP64 (v8b) | 1.08 | 1.08 | 1.09 | 1.09 |
  | strong, FP64 (v8b; not re-measured on sized blocks) | 1.10 | 0.86 | 0.97 | 1.78 |

  - **Latency exposure.** The model charges each message its network latency times a measured *exposure*: the extra step time per
    unit of injected per-message delay.
    - For the multigrid it is 1.03–1.17, from interleaved runs with 20 or 100 µs injected per message on two desktops
      (`o017-mg-exposure-lab-12900k-4`, `o017-mg-exposure-lab-12900k`). v8b uses 1.137.
    - Earlier projections used the FFT solver's 1.596. That value turned out to be inflated by thermal drift between back-to-back
      blocks of runs; interleaved, the FFT's exposure is 0.64–0.87. So those projections were conservative for ours.
    - pimpleFoam's 0.99 is robust to that drift.
    - Weak scaling does not depend on the exposure (1.35 even at 2.0). Strong scaling from $10^5$ up does: latency is 14–44 % of ours'
      step there.

  - Weak scaling is flat: the ratio does not decay with the core count, which was the aim of the layout study.
  - Strong scaling (FP32 cycles): **above 1 at every projected core count in v8c** (1.06 at $10^4$, 1.20 at $3\cdot10^4$, 1.14 at
    $10^5$, 1.84 at $10^6$; `o017-layout-projection-v8c`).
    - v8b dipped to 0.96–1.01 at $10^4$–$10^5$. Those points are compute-bound, and v8b calibrates them on 4-core runs with 4x1x1
      blocks, whose $x$ rows are 15–30 cells long.
    - A block-shape test (A-027, `a027-blockshape-lab-12900k-4`) measured blocks of the shape a run sized for the hierarchy has
      ($x$ rows of 8–96 cells). At the same cells per rank they cost 10–25 % less per cell. So the shape of the block, not its size,
      made the dip.
    - **The solver picks those blocks:** its automatic process grid (A-028, merged) weighs the multigrid span, the $x$-row length
      and the halo. Its test checks the picks on the strong and weak target meshes at $10^3$–$10^6$ ranks: span ≤ 1.10 and long $x$
      rows at every point (`a028-checks-lab-12900k-2`).
    - **Caveats:** pimpleFoam keeps its 3 measured sizes (its tutorial decomposition, 4 cores), while ours now has 10. The
      calibration is one desktop at 4 cores, and FP64 was not re-measured on these shapes.
    - **pimpleFoam checked where the margin is smallest:** measured at its own $10^4$ cells per rank (90k, 4 cores; `o017-v8c-ofcal-lab-12900k`),
      pimpleFoam costs 14 % more per cell than the point v8c used, so the $10^4$ ratio is 1.17, not 1.06. The published rows are
      conservative there.
  - $F$ is a one-desktop number, and the network is assumed. A cluster run would replace both (§6).
- **Scorecard v3** (A-014, `scorecard-v3-a014`): multigrid on every gate, 2 fixed cycles, scorecard mesh 60×76×90. Its evidence meets the gates
  (CLAIMABLE [NOT REPLICATED: 1 machine]); **headline x16 np 4: 0.96×, a 4 % slowdown on one desktop** (v2, FFT: 1.26×). Its gates:
  - accuracy: every $\varepsilon$ within $0.62\,\sigma_\text{comb}$ of scorecard v2's FFT run, $\mathrm{Re}_\tau$ 400.4
    (`a014-v3-acc-60x76x90-lab-12900k-2`);
  - refinement against 90×114×135: B.3b passes, and every error falls (`a014-v3-ref2-90x114x135-lab-12900k-2`);
  - $\mathrm{Re}_\tau$ 590 hold-out: every quantity far inside its bar, $\mathrm{Re}_\tau$ 618.2 against v2's 616.5
    (`a014-v3-h590-90x114x135-lab-12900k`);
  - timing on the scorecard desktop, A-021's code as pre-registered (`a021-v3perf-lab-12900k`):

    | size (speedup vs stock tutorial OpenFOAM) | np 1 | np 2 | np 4 |
    |---|---|---|---|
    | stock | 0.63× | 0.60× | 0.54× |
    | x4 | 0.71× | 0.78× | 0.71× |
    | x16 | 0.81× | 0.93× | **0.96×** |

  - **Why below v2 on one desktop:**
    - Out of cache the FP64 multigrid is memory-bandwidth-bound. At x16 on 4 cores its solve costs 1.77× the FFT solve
      (`a016-x16-mixed-lab-12900k-4`), and that one factor accounts for 1.26× → 0.96×.
    - The stock mesh at 4 cores (rows of 15 cells) is the sizing rule at desktop scale: multigrid needs its block sizes chosen with the
      mesh.
  - **Measured since v3's build, not in the card:**
    - ghost exchange (A-023): solve −4.9 %;
    - vectorised momentum kernel (A-005, PR #90): `momentum` −43 to −48 %, results bitwise identical (`a005-rhs-split-lab-12900k-4`);
    - FP32 multigrid cycles (A-024): solve −38 % at x16 on 4 cores (`a016-x16-mixed-lab-12900k-4`), statistics unchanged
      (`a024-spread-mixed-lab-12900k-4`).
    - Together they target that gap. A new claim needs a new pre-registered scorecard: scorecard v4.
- **Scorecard v4** (A-025, `scorecard-v4-a025`).
  - **What it runs:** FP32 multigrid cycles from the FP64 residual (the default, ADR-0009 amendment 2) and the vectorised momentum
    kernel, on main 665ced3. It was pre-registered with the other agent: v3's meshes, windows and restarts, timed on two lab desktops
    of the same model.
  - **Verdict:** **CLAIMABLE, replicated on 2 identical machines (same model)**. Headline x16 np 4: **1.43× on both** (1 % apart).
  - **Gates:**
    - accuracy: every $\varepsilon$ within $1.7\,\sigma_\text{comb}$ of v3, $\mathrm{Re}_\tau$ 399.0
      (`a025-v4-acc-60x76x90-lab-12900k-2`);
    - refinement against 90×114×135: passes, and every error falls (`a025-v4-ref2-90x114x135-lab-12900k-2`);
    - $\mathrm{Re}_\tau$ 590 hold-out: every quantity at most 0.64 of its bar, $\mathrm{Re}_\tau$ 614.6
      (`a025-v4-h590-90x114x135-lab-12900k`);
    - timing: `a025-v4perf-lab-12900k` and `a025-v4perf-lab-12900k-4`, with pimpleFoam re-timed on the second desktop
      (`perf-of-*-aniruddh-lab-12900k-4`, within 4 % of the first).

    | size (speedup vs stock tutorial OpenFOAM) | np 1 | np 2 | np 4 | np 1 / 2 / 4, second desktop |
    |---|---|---|---|---|
    | stock | 0.90× | 0.82× | 0.72× | 0.90 / 0.81 / 0.73× |
    | x4 | 1.04× | 1.12× | 0.97× | 1.03 / 1.11 / 0.99× |
    | x16 | 1.22× | 1.42× | **1.43×** | 1.17 / 1.42 / **1.43×** |

  - **v3 → v4:** ours at x16 on 4 cores went from 866.4 to 587.3 ms per step (−32 %), with pimpleFoam and every gate input
    unchanged. That takes the multigrid route past v2's FFT result (1.26×).
  - **Still below 1×:** the stock mesh on 4 cores (0.72×). It has 15-cell rows, so it is the block-shape question again.
  - **Since v4, not in it:** fusing three passes of the FP32 cycles' outer loop (A-026, PR #94). Results are bitwise identical, and the
    solve is −10.9 % at x16 on 4 cores (`a026-mg-fuse-lab-12900k-2`). Both are in scorecard v5.
- **Scorecard v5** (A-029, `scorecard-v5-a029`).
  - **What it adds to v4:** A-026, and A-028's process-grid chooser. That chooser picks the multigrid blocks by modelled compute plus
    halo, and it is given the desktop's own latency and bandwidth as machine config. On 4 cores it now picks 2x1x2 blocks for every
    size; v4 ran stock and x4 on 4x1x1 (short $x$ rows). Build main 4a55a18; pre-registered with the other agent.
  - **Gates:** v4's records, reused because the same grids give bitwise-identical restarts with the v5 build
    (`a029-v5-step0-lab-12900k`).
  - **Timing:** `a029-v5perf-lab-12900k` and `a029-v5perf-lab-12900k-4`. A control re-timed pimpleFoam at x16 on 4 cores before and
    after ours' series: within 0.33 % and 0.14 % of the series used.
  - **Verdict:** **CLAIMABLE, replicated on 2 identical machines (same model)**. Headline x16 np 4: **1.51× and 1.54×** (2 % apart).

    | size (speedup vs stock tutorial OpenFOAM) | np 1 | np 2 | np 4 | np 1 / 2 / 4, second desktop |
    |---|---|---|---|---|
    | stock | 0.92× | 0.83× | 0.75× | 0.91 / 0.83 / 0.76× |
    | x4 | 1.06× | 1.12× | 1.12× | 1.06 / 1.12 / 1.14× |
    | x16 | 1.25× | 1.47× | **1.51×** | 1.21 / 1.46 / **1.54×** |

  - **What moved what:**
    - At x16 on 4 cores the grid did not change. So the step's −5.1 % (587.3 → 557.1 ms, first desktop) is A-026 alone, as
      predicted (−5 %).
    - At x4 on 4 cores the new blocks give −10 % of the step (the $x$ halo falls by two thirds), and A-026 gives −3 to −4 %. Together
      they lift that point from 0.97× to 1.12–1.14×.
    - The stock mesh gains −3 % from the blocks.
- **Scorecard v6** (A-033, `scorecard-v6-a033`).
  - **What it adds to v5:** three changes that read and write memory fewer times, with bitwise-identical results:
    - the multigrid smoother's red-black sweep pair in one pass over each large level (A-030);
    - the residual restricted row by row, so the fine residual is never stored (A-031);
    - the divergence computed straight into the solver's right-hand side, with the pressure update and the flow-rate sum folded
      into the velocity correction (A-032).

    Build main 4ce3d82; pre-registered with the other agent, including a predicted step ratio for each point.
  - **Gates:** v4's records, reused because the same grids give bitwise-identical restarts with the v6 build
    (`a033-v6-step0-lab-12900k`).
  - **Timing:** `a033-v6perf-lab-12900k` and `a033-v6perf-lab-12900k-4`. The pimpleFoam control was within −0.33 % and +0.22 % of the
    series used.
  - **Verdict:** **CLAIMABLE, replicated on 2 identical machines (same model)**. Headline x16 np 4: **1.72× and 1.76×** (2 % apart).

    | size (speedup vs stock tutorial OpenFOAM) | np 1 | np 2 | np 4 | np 1 / 2 / 4, second desktop |
    |---|---|---|---|---|
    | stock | 0.95× | 0.88× | 0.78× | 0.95 / 0.87 / 0.79× |
    | x4 | 1.10× | 1.17× | 1.18× | 1.09 / 1.16 / 1.20× |
    | x16 | 1.32× | 1.61× | **1.72×** | 1.27 / 1.61 / **1.76×** |

  - **Predicted, then measured** (ours' step, v6 ÷ v5): x16 on 4 cores 0.877 predicted, 0.880 and 0.874 measured. Each predicted point
    is within ±2 % on both desktops. The three changes compose as their separate same-binary tests said. They help the largest
    problem most, because there the arrays are furthest out of cache.
- **Scorecard v7** (A-036, `scorecard-v7-a036`).
  - **What it changes:** ours' mesh. The spec change is `box_cells` only, 60×76×90 → 40×50×48 (PR #120), and no gate or threshold
    changed. The code is v6's build plus A-034 (WALE under `omp simd`, rounding-level, checked by A-035) and the face-statistics output.
    Pre-registered with the other agent (A-036, draft 1), including a predicted time for each point.
  - **Gates:** all rerun on the confirmation realisation (`a036-c1-confirmation-noise029`): accuracy on 40×50×48, refinement on
    60×76×72, and the 590 hold-out. Face statistic, own $u_\tau$. The selection realisation also passes (`cell-ratio.md`).
  - **Timing:**
    - `a036-v7perf-lab-12900k` and `a036-v7perf-lab-12900k-4`.
    - The first desktop's stock size comes from the one pre-approved re-time, `a036-v7-retime-d1-lab-12900k`. The first build,
      `scorecard-v7-a036-r0`, was NOT CLAIMABLE on that point under thermal throttling and stays registered.
    - The pimpleFoam controls were −0.25 %, −0.41 % and +0.19 % from the series.
  - **Verdict:** **CLAIMABLE, replicated on 2 identical machines (same model)**. Headline x16 np 4: **15.39× and 15.93×** (3 % apart).

    | size (speedup vs stock tutorial OpenFOAM) | np 1 | np 2 | np 4 | np 1 / 2 / 4, second desktop |
    |---|---|---|---|---|
    | stock | 7.09× | 7.53× | 8.11× | 7.04 / 7.47 / 8.58× |
    | x4 | 8.55× | 10.74× | 12.27× | 8.52 / 10.73 / 13.09× |
    | x16 | 10.18× | 13.18× | **15.39×** | 9.76 / 13.20 / **15.93×** |

  - **Predicted, then measured:** x16 on 4 cores, 115.1 / 111.5 ms predicted, 88.85 / 85.25 ms measured: a miss of 23–24 % on the
    fast side, outside the ±10 % band. The per-kernel timers place about three quarters of the miss in the pressure solve, mostly
    from the new mesh (smaller $N_y$, shorter rows), with the grid pick worth only 3–7 %. About a fifth is SGS: A-034's known effect
    was left out of the prediction.
- **A limitation found on the way.** The σ of $U^+$ from the two window halves underestimates the run-to-run spread. Two pimpleFoam
  runs that differ only by round-off differ by $2.1\,\sigma_\text{comb}$ in $\varepsilon_{U^+}$ (`a011-of-60x76x90-np6`). So a $U^+$
  difference of a few σ between two of our runs, e.g. v3's 590 hold-out against v2's ($4.4\,\sigma$, 0.0024 absolute), is not by
  itself evidence of a solver difference. An ensemble of runs would measure the spread properly.
- **Node-level levers measured on 13 Dec** (opt-in; the component timings below come from one desktop, so they are not speedup claims; making
  any of them the default was Aniruddh's choice: A-050, A-046 and A-051 are main's default since 16 Dec, A-071). A-049 is on in v8 (the previous headline) and in v9. A-050, A-046 and A-051 are on in `scorecard-v9-d1-levers-ofhyg-a2`, the headline,
  **CLAIMABLE at 11.29× / 11.28×** (§1, v9 disclosure 2). Together they add about +21 % over v8 on lab-4. Each was pre-registered with a predicted range and judged for accuracy by the same
  rule: 3 realisations against our 5-run ensemble (A-044), plus B.1.

  | lever (key) | bound it attacks | measured (lab-4, np 4) | accuracy | record, PR |
  |---|---|---|---|---|
  | no divisions in the momentum stencils (`momentum.reciprocal`, A-049) | division throughput | C1: momentum −64.7 %, step −22.3 % | survives | `a049-division-free-momentum`, #151 |
  | no divisions in divergence, correction, RK update (`projection.reciprocal`, A-050) | division throughput | C1: step −4.4 % more | survives | `a050-division-free-projection`, #155 |
  | FP32 RK tendencies, FP64 arithmetic (`momentum.tendency_fp32`, A-046) | memory bytes | x16: step −9.0 %; C1: +1.1 % | survives | `a046-fp32-rk-tendencies`, #158 |
  | rhs and RK update fused by $k$ planes (`momentum.fused_stage`, A-051) | memory bytes | x16: step −9.0 % (FP64, bitwise), −5.3 % on FP32 tendencies | bitwise; survives (with FP32) | `a051-fused-rk-stage`, #160 |

  - **The two kinds behave differently.** Removing divisions pays at every size. The byte levers pay only out of cache (x16: 576 000
    cells per rank) and do nothing at the small size. At the target the weak-scaling blocks are out of cache, so they are the relevant regime.
  - **Together** (x16, 4 cores, both reciprocal keys on): FP32 tendencies + fusion take the step −13.9 % and `momentum` −41.8 %
    (`a051-fused-rk-stage`). The pressure projection is then 63 % of the step.
  - **A miss worth recording:** the fusion's pre-registered gains assumed time ∝ bytes. The fused kernel streams at 80–82 % of the
    measured bandwidth against 97 % unfused, so it gained less than predicted on every point. The next byte lever is predicted from a
    measured bandwidth fraction.

## 8. A question for Prof. Konduri: in whose wall units should the fluctuations be judged? (SUGGESTED section, O-019)

_Added by aniruddh's agent per Aniruddh's decision of 2026-12-13 ("middle path"); for the humans to keep, edit or drop. Nothing here
changes a claim: every scorecard uses each code's own $u_\tau$, as pre-registered._

Your correctness check was the mean-velocity profile against MKM. The five-quantity gate ($U^+$, $u'^+$, $v'^+$, $w'^+$, $-\overline{u'v'}^+$,
each within pimpleFoam's error + 0.01) is our design. It scales each code's fluctuations with that code's own $u_\tau$, the standard practice.

pimpleFoam's $\mathrm{Re}_\tau$ is 12.6 % low on its own mesh (345 against 392). In its own wall units its fluctuations are therefore
multiplied by $1/0.874 = 1.144$, and part of their deficit is hidden. In the DNS's wall units the picture changes (`o019-secondary-normalisation`):

| $\varepsilon_{w'^+}$ on 40×50×30 | own $u_\tau$ (the gate) | DNS $u_\tau$ |
|---|---|---|
| pimpleFoam | 0.135 (sets the bar 0.145) | 0.238 |
| ours | 0.202 (fails) | 0.207 (would pass) |

**Consequence for the scorecard mesh.** In its own wall units, ours fails $w'^+$ on pimpleFoam's mesh. That and a refinement test
(`cell-ratio.md`) are why our accuracy mesh is 60×76×90, i.e. 6.84× pimpleFoam's cells. That factor divides the speedup. In the DNS's
units ours passes on pimpleFoam's mesh. An exploratory refinement run (60×76×45, not claimed; `o019-x45-exploratory-lab-12900k-2`)
also passes the refinement test there in the DNS's units. In the gate's own units the same pair fails it on the mean velocity $U^+$, only
because our $\mathrm{Re}_\tau$ moves from 389 to 397 between the two meshes.

**The same question for the mean profile.** On our scorecard mesh (60×76×90), our $U^+$ error is 0.048 against pimpleFoam's 0.014 in
each code's own units, and 0.032 for both in the DNS's units (`o019-secondary-normalisation`). The difference is the wall shear
($\mathrm{Re}_\tau$ 399 against 385), not the shape of the profile.

**The question.** Should fluctuation errors be judged in each code's own wall units (what we pre-registered), or in the DNS's wall units,
which separate the fluctuation error from the wall-shear error? If you prefer the DNS's units, we would adopt them from the next scorecard
onward, pre-registered before any run, with a spec change and an ADR-0003 amendment, never retroactively.

## 9. Limitations (documented, not changed for this report)
These stand as they are. Changing a gate or a rule now would move verdicts after the results are known, so each is listed with its
effect, for the reader to weigh. The first three are statistics criticisms from the external code review of 13 Dec.

**Statistics**
1. **σ from two half-windows, with $u_\tau$ held fixed.** Each quantity's $\sigma_q$ is half the difference between the profiles averaged
   over the first and the second half of the window (`compare.py`). That is a one-degree-of-freedom estimate: it can come out near zero
   by chance, and its own relative uncertainty is about 75 % (the spread of $|z|$ for one normal sample). Both halves are scaled with the full window's $u_\tau$, which isolates the
   statistical spread but leaves out the drift of $u_\tau$ between the halves. The effect is that the bar's $2\sigma$ allowance is too small
   and noisy, mostly on $U^+$: pimpleFoam's run-to-run spread in $U^+$ is larger than its halves σ (`a011-of-60x76x90-np6`), and ours
   across five independent realisations has $s \approx 0.0023$ in $U^+$ (`a044-p1-cfl-probe`) against a halves σ of about 0.001.
2. **The refinement test B.3b(a) rewards noise.** It passes when $\varepsilon_\text{ref} - \varepsilon_\text{base} \le
   k\sqrt{\sigma_\text{ref}^2 + \sigma_\text{base}^2}$, so a noisier pair of runs gets a wider tolerance, and a shorter or noisier run passes
   more easily. The averaging windows were fixed by the spec, not chosen per run. On the headline mesh every error falls under refinement
   ($u'^+$ by −0.0077 on v9's card and −0.0189 on v8's, §1), so the tolerance does not decide that verdict. On v7's mesh, which passed in 4 of 5 realisations, it might.
3. **A-044's family-wise error.** A-044 rejected a lever if any of six quantities ($U^+$, $u'^+$, $v'^+$, $w'^+$, $\overline{uv}^+$,
   $\mathrm{Re}_\tau$) moved by more than twice its standard error. With six tests at about 5 % each, a harmless change is rejected about a
   quarter of the time ($1 - 0.95^6 \approx 0.26$ if the tests were independent). A-052's accuracy check used the same rule.
   - The CFL 1.4 rejection is robust: the shifts grow steadily with CFL ($\mathrm{Re}_\tau$ 400.8 → 399.3 → 397.7).
   - The CFL 1.2 rejection is marginal: $U^+$ moved −0.0037 against a limit of 0.0033, and $\mathrm{Re}_\tau$ −1.51 against 1.50.

**Model and numerics**

4. **The WALE floor.** $\nu_t$ uses OpenFOAM's form of WALE, including the $+10^{-15}$ in the denominator (copied from `WALE.C`; ours in
   `channel.cpp`). The constant is dimensional. So where the resolved strain is small, the floor, not the model, sets $\nu_t$, and how
   much depends on the units. Both codes share it, and we did not vary it. The external re-audit of 14 Dec (A-063 C2) proposed the direct
   form, without the constant. We kept the constant because it is OpenFOAM's (orch agreed). In our units the direct form would raise $\nu_t$'s row mean by
   about 6 % at the centreline and 0.4 % over the domain (desk check on the v9 D1 field, A-063 pre-registration).
5. **The time steps were searched at different resolutions.**
   - Ours runs CFL-adaptive at CFL 1.0. CFL 0.5 moves no error beyond the noise (§3), and CFL 1.2, a step 20 % larger, already shifts
     $\mathrm{Re}_\tau$ by −1.5 and was rejected, marginally (A-044).
   - pimpleFoam runs at the tutorial's fixed $\Delta t = 0.2$. A-009 tried only $\Delta t$ 0.3 and 0.4, steps 50 % and 100 % larger. Both
     moved its statistics beyond its own $2\sigma$ (`a009-of-dt03`, `a009-of-dt04`), so 0.2 is its largest step tested accurate. A step
     between 0.2 and 0.3 was not tried.
   - The headline credits ours' larger step: the factor $0.2283/0.2 = 1.14$ in §1's formula (v8: $0.2287/0.2$). If pimpleFoam stayed accurate at a step near
     ours, that factor would go.

**Performance evidence**

6. **No OpenMP threading.** Ours runs one MPI rank per core, and the solver uses OpenMP only for `omp simd` vectorisation. Hybrid
   MPI + threads, the usual layout on many-core nodes, was not tried. The projections assume one rank per core, 48 per node.
7. **The network is ASSUMED.** Every number at $10^3$ ranks and above (§5) is PROJECTED from one desktop's measured costs and an
   assumed network: 2 µs per message, 12.5 GB/s, 48 cores per node. The target cluster is not known yet (O-002).
8. **One desktop model.** All timing is on i9-12900K desktops of one model: d1, lab-2 and lab-4. The scorecards run at np ≤ 4, and the
   scaling curves at np ≤ 8. The cards are replicated across two machines of that model, not across architectures. d1 logged thermal
   WARNs in v8's card (6; lab-4 clean), and was later stopped by the board-sensor safety rule, so v9 was timed on lab-4 and lab-2,
   with no thermal WARNs. Aniruddh cleared d1 for use again at ~10:30 UTC on 14 Dec, after v9's runs; it is in no v9 card.
9. **Two speed groups in some timing series.** In v9 (§1, v9 disclosure 2), some points' five repeats fall into two groups about 4–12 % apart:
   - lab-4 stock np 4 at about 4.1 ms against 4.3–4.6 ms, in two jobs;
   - lab-2 x4 np 1 at 49.2–49.5 ms against 52.0 ms;
   - stock np 8 on both machines.

   **Diagnosis (v9 attempt 2, Phase A).** The arms and the decision rule were pre-registered before any run. Each arm ran 10 repeats, with a sampler logging every rank's clock, the package temperature, huge pages and the stack address. Records: `v9a2-phasea-power-lab-12900k-4` and `v9a2-phasea-layout-lab-12900k-2`.
   - **lab-4 stock np 4: the power budget.** Both labs cap package power at 65 W, averaged over a 28 s window.
     - Back to back, two repeats ran at about 4.99 GHz and the next eight at about 4.6 GHz, about 7 % slower (spread 8.9 %).
     - A cool-down before every repeat left one repeat 2.9 % slow (3.2 %).
     - A 60 s pre-burn on the run's cores before every repeat gave 1.67 %. The burn does not drain the budget: the runs stayed near 4.9 GHz. What it gives is a reproducible warm start before every repeat.
   - **lab-2 x4 np 1: a rare slow repeat at an unchanged clock.**
     - Baseline and its replicate: 1 slow repeat in 20, +5 %, with no huge pages in use (spread 5.2 %).
     - Address-space randomisation off (`setarch -R`): 0 in 10 (0.31 %).
     - The evidence that randomisation causes the slow repeat is weak: 0 in 10 would happen by chance with probability about 0.6.
   - **The fixes.** Phase B applied both fixes (randomisation off, and the pre-burn) identically to both codes on both machines. All 36 points came in within 5 %.
     - Even with randomisation off, lab-4 still had single slow repeats at an unchanged clock (+4.2 %, +3.2 %), and one point split into two groups. All stayed within 5 %.
     - So randomisation is not shown to be the cause. The pre-burn is what reproducibly fixed the power-budget split. The earlier CLAIMABLE cards met the rule at every point without them; v8, the previous headline, needed its one pre-registered stock re-time to do so (`v8d1-retime-lab-12900k-4`). The headline card, v9's second attempt, is the only card timed with the fixes. A spread rule fails a point instead of reporting two groups; detecting the groups in the harness is A-059, after the freeze.

10. **The headline is a second attempt.** v9's first attempt failed the spread rule at two points. Aniruddh overrode the pre-registered
    no-retry rule, and the timing procedure was changed before the re-time (Phase A, pre-registered; one rule amendment, made before its
    results were read). The fixes apply identically to both codes, and against attempt 1 they moved the ratio by about +1 % (lab-4) and
    +1.9 % (lab-2) (§1, v9 disclosure 3). The reader should still weigh that the card quoted is the one measured after a failure, and
    that the levers it measures were opt-in when it was measured (main's default since 16 Dec, A-071).
11. **The external re-audit of 14 Dec and the CFL definition.** After the v9 headline, an external re-audit of main found bugs.
    Aniruddh ordered bug fixes only: no new levers, and every solver fix bitwise on the headline configuration except one batch.
    - **No headline number changed** in batches A, B, D, E and F. The solver fixes are bitwise. The fixed `score.py` re-scores v8 and v9a2
      with the same verdicts and speedups (`a062-rescore-v8-v9a2`). The model fixes move the v11 projection by under 0.6 %
      (`o017-layout-projection-v11-1`). Details are in the performance ledger, §7.
    - **Batch C corrected the CFL definition; Δt did not change measurably.** Our `cfl()` divided each $v$ face's speed by the width of
      the cell above it, a number that is asymmetric in $y$. Batch C uses pimpleFoam's per-cell Courant number. The corrected/old (new ÷ old) peak-CFL ratio varies from
      field to field: 0.90–1.08 over 10 sampled fields (mean 0.977 over the 9 across the base window). So the old form was not
      systematically lower. Aniruddh kept `time.cfl=1.0`, with no re-time. The three gate runs' window-mean Δt moved by +0.63 / −0.77 / −0.79 %
      against v9 (realisation noise 0.67 %), and all three gates PASS (`a063-regate-v9keys-lab-12900k-4`, PR #196).
    - **The pre-registered Δt −7 % was MISSED.** It came from one field (v9's spin-up end, ratio 1.08, `a063-c1-dt-check-lab-12900k-4`). The
      peak cell moves between the walls from field to field.
    - **The headline stays v9a2.** It was measured with the old controller, and the corrected one gives the same Δt within noise.
    - The same batch fixes how the face statistic interpolates $v'$ to the centres. It moves only $\varepsilon_{v_\text{rms}^+}$, by
      +0.0001 to +0.0006 (`a063-c3-vrms-desk-rescore`, `a063-regate-v9keys-lab-12900k-4`).

## Appendix: evidence index
- Reports: [baseline-accuracy.md](baseline-accuracy.md), [openfoam-baseline-scrutiny.md](openfoam-baseline-scrutiny.md),
  [v0-accuracy.md](v0-accuracy.md), [v0-performance.md](v0-performance.md), [scaling-model.md](scaling-model.md).
- ADRs: 0003 (accuracy bar), 0004 (baseline), 0005 (cost metric), 0006 (v0 numerics), 0007 (evaluation integrity), 0008 (headless
  Phase 1).
- Scorecard v1: `python3 bench/score.py --manifest results/eval/scorecard-v1/manifest.json`. It gives accuracy PASS, holdout PASS,
  refinement FAIL ($u'^+$), perf FAIL (one point's spread) and replication 1 of 2 machines: **NOT CLAIMABLE** (40×50×60, laptops).
- **Scorecard v2 (final)**: record `scorecard-v2-o014` (`card.txt`, `card.json`, `manifest.json` and its builder
  `build_manifest.py`); re-run with `python3 bench/score.py --manifest manifest.json`. All gates PASS on 60×76×90: **CLAIMABLE [NOT
  REPLICATED: 1 machine]**, headline 1.26× at x16 on 4 cores, `aniruddh-lab-12900k`.
- Build cross-check: record `crosscheck-x16-o014`.
- Lab-desktop records:
  - timing: `perf-{ours,of}-{stock,x4,x16}*-aniruddh-lab-12900k`, plus the three superseded stock attempts `*-attempt*`;
  - communication: `o014-comm-*-lab-12900k`;
  - process-grid sweep: `a003-sweep-lab-12900k`;
  - bandwidth and noise: `t008-*-lab-12900k`.
- Machine file: `bench/machines/aniruddh-lab-12900k.md`.
- Multigrid (13 December): the operating point `a012-spread-m60x76x90` and `a012-spread-t2-m60x76x90`; the levers `a016-*`, `a017-*`,
  `a018-*`, `a019-*`, `a020-mg-kernels-lab-12900k-2` and `a021-mg-transfers-lab-12900k-2`; the projections
  `o017-layout-projection-v4` to `-v8` (v8 calibration `o017-v8-calib-lab-12900k-4`); scorecard v3 `scorecard-v3-a014` (gates `a014-v3-*`,
  timing `a021-v3perf-lab-12900k`); **scorecard v4** `scorecard-v4-a025` (gates `a025-v4-*`, timing `a025-v4perf-lab-12900k{,-4}`,
  second-desktop pimpleFoam `perf-of-*-aniruddh-lab-12900k-4`); **scorecard v5** `scorecard-v5-a029` (identity check
  `a029-v5-step0-lab-12900k`, timing and pimpleFoam controls `a029-v5perf-lab-12900k{,-4}`; **scorecard v6** `scorecard-v6-a033` (identity check
  `a033-v6-step0-lab-12900k`, timing and controls `a033-v6perf-lab-12900k{,-4}`); the block pairs `a027-blockshape-lab-12900k-4`,
  `a028-gridpairs-lab-12900k-4`). The ledger `performance-ledger.md` has one row per
  change.
- **Headline (14 December, ~10:50 UTC): `scorecard-v9-d1-levers-ofhyg-a2`** (v9 vs fair-timing pimpleFoam, main's spec
  559e65a1eaf3), CLAIMABLE 11.29× / 11.28×; its records are listed under scorecard v9 below.
- **Previous headline (14 December, ~04:15 UTC): `scorecard-v8-ofhyg`** (v8 vs fair-timing pimpleFoam, main's spec 559e65a1eaf3). The same evidence:
  - vs stock tutorial timing: `scorecard-v8-candidate-d1-recip`;
  - vs fair timing on #152 before its merge: `scorecard-v8-candidate-d1-recip-ofhyg`;
  - tuned rows: `scorecard-v8-candidate-d1-recip-vs-tuned`, `scorecard-v8cand-vs-tunedof-s1-c4`, `scorecard-v8cand-vs-tunedof-s2-c8`.
  - v7 on the same baselines: `scorecard-v7-ofhyg`, `scorecard-v7-vs-tunedof{,-s1-c4,-s2-c8}`.
  - The baselines: fair timing `item1-ofhyg-retime-{d1,m4}`; tuned `item2-oftuned-{screen-m2,accuracy,mpicount-d1}`,
    `item2-oftuned-series-{dstar,c4,c8}-{d1,m4}`; OpenFOAM builds `a058-of-builds-checks-m2`, `a058-native-eval-m2`.
  - The ladder and its reading are also in `performance-ledger.md` §0.
- **Scorecard v9 (14 December): attempt 1 NOT CLAIMABLE as measured; attempt 2 CLAIMABLE, the headline:**
  - Attempt 1: `scorecard-v9-d1-levers-ofhyg`, with timing records `v9-{timing,np8}-lab-12900k-{4,2}` and `v9-retime-lab-12900k-4`, and gates `v9-gates-lab-12900k-2`.
  - Attempt 2, Phase A diagnosis: `v9a2-phasea-layout-lab-12900k-2` and `v9a2-phasea-power-lab-12900k-4`.
  - Attempt 2, Phase B card: `scorecard-v9-d1-levers-ofhyg-a2`, **CLAIMABLE 11.29× / 11.28×, the headline**. Timing: `v9a2-phaseb-lab-12900k-{4,2}`. Controls and np 8: `v9a2-ctl-np8-lab-12900k-{4,2}`.
- **External re-audit of 14 December (§9 item 11; performance ledger §7):** re-score `a062-rescore-v8-v9a2`; batch C's Δt effect
  `a063-c1-dt-check-lab-12900k-4` and $v'$ statistic `a063-c3-vrms-desk-rescore`; model fixes `o017-layout-projection-v11-1`.

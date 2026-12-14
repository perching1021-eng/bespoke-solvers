---
id: A-036
title: Cell-ratio candidate meshes from O-019 (C1 40x50x48 centre / C2 40x50x40 face statistic) through the full gates unchanged
status: done
owner: aniruddh
phase: pp1f
module: cases/channel395
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-14
---

## Goal
Cut the cell ratio (60x76x90 = 6.84x pimpleFoam's 40x50x30) with a coarser accuracy mesh that passes the **full** gates unchanged: the bar
(B.1), B.3b (refined by 1.5 in every direction, not significantly worse, and passes the bar), and the 590 hold-out. From O-019's evidence,
not by trying meshes until one passes.

## Evidence (O-019)
- `o019-facts-from-records`: the w'+ failure at 40x50x30 is the binding gate there; the u'+ B.3b(a) failure from 40x50x60 is coarse-mesh
  error cancellation (near-wall overshoot at Δx+ 40 against an outer deficit of about 0.1 that refined meshes of both codes share).
- `o019-h1-h3-h4-lab-12900k-2`: the face statistic lowers ε w'+ at 40x50x30 by 0.059 (0.1986 -> 0.1397; ε+2σ 0.1503, bar 0.1447). The box
  is not the cause of the outer u'+ deficit (H4 rejected); more SGS dissipation makes w'+ worse (H3 rejected).
- ε w'+ falls steeply with nz at fixed nx = 40: centre 0.1986 (nz 30), 0.0746 (nz 60); face 0.1397, 0.0615.

## Pre-registration (draft; runs wait for orch's OK)
Two candidates, one per statistic. The statistic in force decides which one counts; the other is reported, not used.

| | statistic | base 395 | B.3b refined | 590 hold-out | cells / pimpleFoam |
|---|---|---|---|---|---|
| **C1** | centre (`profile.csv`, as today) | 40x50x48 | 60x76x72 | 60x76x72 (590 grid) | 1.60 |
| **C2** | face (`profile_face.csv`, needs orch's approval as our reported statistic) | 40x50x40 | 60x76x60 | 60x76x60 (590 grid) | 1.33 |

- Why these nz: Δz+ 16.5 (C1) and 19.8 (C2), the coarsest at which the measured trend puts ε w'+ + 2σ under the bar with margin
  (linear in nz, the conservative interpolation): C1 ≈ 0.124 + 0.014 = 0.138 (power-law fit: 0.102); C2 ≈ 0.114 + 0.014 = 0.128 (0.100).
  nx and ny stay at the tutorial's 40 and 50: x refinement is what moves the near-wall u'+ peak, and keeping Δx+ at 40 keeps Δt large.
- Predictions:
  - B.1 at the base: passes, binding quantity w'+ (C1 margin about 0.007-0.04; C2 about 0.017-0.03).
  - B.3b(a) u'+: C1 is a coin flip (base ≈ 0.066 against refined ≈ 0.08, 2σ_comb ≈ 0.016: the same cancellation as v1). C2 likely passes
    (face u'+ ≈ 0.073 at the base against ≈ 0.06-0.07 refined).
  - Other quantities improve on refinement (as 40x50x60 -> 60x76x90 did).
  - 590 hold-out: unknown. o001-ours-590 (60x76x90) passed; this is coarser in z. A fail here rejects the candidate.
  - Δt at CFL 1 about 0.27-0.29 at nx 40 (R2-R3 ended at 0.25-0.31), against 0.175-0.19 at 60x76x90.
- Recipe (all lab-2, untimed, main + the face-statistic build, both statistics written):
  - from laminar (deterministic noise), ≥ 5000 time units discarded (395) / ≥ 3000 (590, Ubulk 0.21907, re_tau_target 590), then a window
    of ≥ 20 eddy turnovers, statistics every 7 steps, cfl 1, the gate's solver keys (the v4/v6 acc keys: mg fixed 2 mixed cycles);
  - grids from `make_grid.py` with the tutorial's grading (395) and the 590 grid's grading (as `o014h590`).
- Verdict per candidate: adopted iff B.1, B.3b(a)+(b) and the 590 hold-out all pass, by the spec unchanged, with that candidate's
  statistic. If both C1 and C2 fail, report why and stop: no third mesh without a new pre-registration.
- No reuse of gate records. If adopted, a new scorecard (its own pre-registration) times at the new accuracy mesh and Δt.

## What it would change (not a speedup claim)
Cell ratio 6.84 -> 1.60 (C1) or 1.33 (C2), and the accuracy-mesh Δt up by about 1.5x. A speedup is quoted only from the new scorecard.

## Done when
Both candidates' runs registered with the verdicts above, and the ledger/report updated.

## Scorecard v7 pre-registration (draft 1, aniruddh's agent, 2026-12-13 ~09:35 UTC; nothing runs before orch's OK)
Basis: A-036 selected C1 (40x50x48, face statistic) on one realisation (`a036-cell-ratio-candidates-lab-12900k-2`); orch's decision
08:49 UTC, option (b1). Stages 2-5 happen only if stage 1 passes.

**Stage 1: confirmation realisation (untimed; decides whether v7 exists).**
- Build: a main whose `solvers/` tree equals A-036's (75d812b; includes A-034 #109 and the face statistic #111). The job checks
  `git diff --quiet 75d812b HEAD -- solvers/` and runs the full ctest, as job 352 did.
- Recipe: job 352's C1 recipe exactly (keys, `make_grid.py` arguments, chunked spin-up from laminar, t ≥ 5000 / 3000 (590) discarded
  exactly, window ≥ 20 eddy turnovers, statistics every 7 steps, np 4 on P-cores 0-3, `run.dims` auto with default α/β). **One change:**
  `--set run.noise=0.29` on every run (it acts only on the laminar start; restarts carry the state).
- In parallel, one run per machine, each otherwise idle: base 40x50x48 on d1, refined 60x76x72 on lab-2, 590 on 60x76x72 on lab-4.
- Evaluation: `results/a036/eval_a036.py` and `eval_a036_secondary.py`, unchanged. Verdict on the face statistic, own $u_\tau$, spec
  unchanged: PASS iff B.1, B.3b(a)+(b) and the 590 hold-out all pass. Centre statistic and DNS $u_\tau$ reported beside it, not used.
- One draw. No re-run, whatever it shows. Both realisations are reported side by side (record, cell-ratio.md, ledger §5, T-020).
- **FAIL:** v6 stays the headline, C1 is a documented near-miss, the spec PR is closed unmerged, no v7. Stop.
- **Predictions:** B.1 passes ($w'^+$ ε + 2σ about 0.09, bar 0.1447). 590 passes. B.3b(a) is the risk: $u'^+$ passed by 0.0004 of 0.0166
  on realisation 1 (about a coin flip on a new draw); own-units $U^+$ moves about 0.0024 per unit of $\mathrm{Re}_\tau$ drift between
  base and refined (A-036: 400.9 → 398.3, −0.0074 against 0.0057), so P(pass) about 0.8. **P(all gates pass) about 0.4.**

**Stage 2: spec PR (protected; orch approves; its own PR).** `bench/eval/spec.json` `codes.ours.geometry.box_cells` [60, 76, 90] →
[40, 50, 48], `_note` updated with the A-036 and confirmation records. Nothing else changes. Opened as a draft now so the diff can be
reviewed; merged only after stage 1 passes, with a `SPEC-CHANGE:` log line. The card's §1-3 do not read `box_cells` (only the
projection does, and its geometry check compares record cells against it), so the change keeps the spec's box mesh equal to the mesh
that is gated and timed.

**Stage 3: harness (code PR; orch reviews).** `bench/perf_channel395.sh` gains `OURS_STEPS` (e.g. `stock=1750 x4=535 x16=260`),
overriding our step count per size; the default is unchanged. Why: the counts (410 / 125 / 60) were set so 60x76x90 runs last ≥ 10 s
(stock np 4) and ≥ 15 s (np 1); on 40x50x48 they give runs 4.3x shorter (stock np 4 about 3 s), the regime in which the spread gate
failed before (O-014 note in the script). v7 uses v6's counts x 4.275 (410400 / 96000): the same cell-steps per run as v6.

**Stage 4: step 0 (untimed; d1 and lab-4).**
- 3-step runs at the 9 timing points on 40x50x48 boxes with v6's keys and the node α/β print the auto pick (A-028 chooser and keys
  unchanged). Those picks are used, with no override, and they are recorded before any timing. Validity ($N_z \bmod p_z = 0$:
  48 / 96 / 192 against $p_z \le 4$; x-pencils) is checked there.
- One `--mpicount` 3-step run at x16 np 4 per machine, for v9's communication check (bytes and messages per step).

**Stage 5: timing (d1 + lab-4, each idle, load < 1.0).**
- v6's harness and procedure: `MESH=40x50x48 DIMS=auto OURS_ONLY=1 VARIANT=mgf2m7 OURS_STEPS=...`; stock / x4 / x16 at np 1, 2, 4;
  5 repeats.
- Keys: v6's (`poisson.solver=mg`, `mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`, `mg_precision=mixed`, `time.cfl=1.0`,
  `run.dims=auto`, `run.grid_alpha_s=5e-7`, `run.grid_beta_s_per_byte=4.7e-10`); A-030..A-034 keys at their defaults.
- pimpleFoam: v6's series (d1 v2 series; lab-4 job 210) with the control rule unchanged: x16 np 4, 3 runs before and 3 after ours'
  series per machine; if the median of the 6 is outside ±3 % of the series value, re-time that machine's whole series in the same
  session, use it, and say so in the card notes.

**Manifest.** A-033's `build_manifest` with: accuracy, refinement and hold-out = the **confirmation** runs (selection-independent;
realisation 1 in the notes), face statistic; configs = their `run.json`; `dt.ours` = the confirmation base run's window mean,
$(t_\text{end} - t_\text{start})/\text{steps}$; `dt.openfoam` 0.2; perf = the v7 records and v6's pimpleFoam series. The card notes
state the face statistic and its disclosure (changed after O-019's finding, fixed before any A-036 run; v2-v6 used the centre
statistic and stay as published), the two-candidate selection, and both realisations.

**Predictions (pre-registered).**
$$S = \frac{c_\text{OF}}{c_\text{ours}} \times \frac{N_\text{OF}}{N_\text{ours}} \times \frac{\Delta t_\text{ours}}{\Delta t_\text{OF}}$$
- pimpleFoam's side is v6's series unchanged.
- $c_\text{ours}$ (s per cell-step) at each new size = v6's measured $c$ at the old size with the nearest cells per rank, on the same
  machine and np: new x16 (1.536M cells) ← old x4 (1.642M); new x4 (384k) ← old stock (410k). Range ±10 %.
- New stock (96k) has no near neighbour: v6 stock x 0.9 (range 0.7-1.1), because the box fits the L3 at np 4. Evidence: A-036's C1 base
  ran 6.29 ms/step at np 4 on lab-2 while another 4-rank job used the other P-cores (65.5 ns per cell-step, against v6 stock np 4 76-80);
  the FFT-era same-build pair 40x50x60 vs 60x76x90 at x16 (main 434e608) gave 0.91-0.94.
- $\Delta t_7/\Delta t_6$ = 0.28375 / 0.174837 = 1.623 (A-036's C1 base; the confirmation run's own mean replaces it, ±1-2 %).
- **Headline, x16 np 4: d1 about 11.9x (10.8-13.2), lab-4 about 12.2x (11.1-13.5).** d1: 13.4 x 1/1.60 x 1.419 = 11.9.
- Per point (script `results/a037/v7_predict.py`, d1 / lab-4):

| size | np | v6 speedup | predicted $c_7$ source | predicted $T_7$ ms | **predicted v7 speedup** |
|---|---|---|---|---|---|
| stock | 1 | 0.95 / 0.95 | v6 stock x 0.9 | 13.7 / 13.7 | 7.4 / 7.3 (6.0-9.5) |
| stock | 2 | 0.88 / 0.87 | v6 stock x 0.9 | 8.7 / 8.7 | 6.8 / 6.7 (5.5-8.7) |
| stock | 4 | 0.78 / 0.79 | v6 stock x 0.9 | 6.9 / 6.6 | 6.0 / 6.1 (4.9-7.8) |
| x4 | 1 | 1.10 / 1.09 | v6 stock | 60.9 / 60.9 | 7.7 / 7.7 (7.0-8.5) |
| x4 | 2 | 1.17 / 1.16 | v6 stock | 38.9 / 38.6 | 8.2 / 8.2 (7.4-9.1) |
| x4 | 4 | 1.18 / 1.20 | v6 stock | 30.8 / 29.2 | 7.6 / 8.0 (6.9-8.8) |
| x16 | 1 | 1.32 / 1.27 | v6 x4 | 245.9 / 246.1 | 9.3 / 8.9 (8.1-10.3) |
| x16 | 2 | 1.61 / 1.61 | v6 x4 | 157.4 / 157.1 | 10.9 / 10.9 (9.9-12.1) |
| x16 | 4 | **1.72 / 1.76** | v6 x4 | 115.1 / 111.5 | **11.9 / 12.2** (10.8-13.5) |

- Whether the card is CLAIMABLE is not predicted: it depends on stage 1 and on replication (d1 vs lab-4, limit 25 %).
- Quote whatever the card shows.

**v9 projection (after v7; before any at-scale statement).** v8c's model (`results/o017abs/proj_abs.py`) with ours' `box_cells`
40x50x48, the compute term refitted on v7's records by v8c's own fit, and the communication plan checked against step 0's
`--mpicount` record. Labelled PROJECTED and registered as its own record. Expected direction only: the large-p gain is smaller than
the single-node gain, because ours has 4.3x fewer cells per rank at the same p and reaches its latency floor sooner. The number is
whatever the model gives.

**Done when (v7):** stage 1 registered with its verdict. If PASS: `scorecard-v7-a036` built on d1 and lab-4 and registered, per point
next to these predictions, ledger §1 row, T-020 headline, and the v9 record.

## Notes log
- 2026-12-13 06:32 UTC aniruddh: created
- 2026-12-13 06:33 UTC aniruddh: claimed
- 2026-12-13 06:39 UTC aniruddh: Amended 06:5x UTC to orch's 06:15 guard rails, before any run. (c) C2's statistic = the methodology change in PR #111 (8109cd4): every variance from its component's own faces (u, w at their faces; v at its y-faces, profile interpolated linearly to the centres; uv as profile.csv, each component averaged once). Rationale is physical (the centre average is a two-point filter of the fluctuation; MKM is a point statistic), not w'+: it makes u'+ WORSE at 40x50x30 (0.072 -> 0.086, o019-h1-h3-h4). Every quantity reported in both statistics side by side, incl. those it makes worse; fresh gates incl. the 590 hold-out. (d) The candidate set is fixed at these two (<= 3), with their refinement pairs and hold-outs, all pre-registered here before any of them runs; every attempt is reported; no third mesh without a new pre-registration. (b) The 4x2x2 box is the case for every A-036 run; the box test stays a diagnostic. Normalisation: own u_tau (the gate); the DNS-u_tau view is reported as secondary, not claimed (Aniruddh's middle path).
- 2026-12-13 06:47 UTC aniruddh: Prediction amended before any run (evidence: o019-x45-exploratory-lab-12900k-2): in own u_tau, B.3b(a) on U+ is a hair-trigger (halves-sigma ~0.001; our Re_tau is not monotone in resolution: z refinement raises it, x refinement lowers it). 40x50x30 -> 60x76x45 fails U+ +0.0189/0.0029 with Re_tau 389 -> 397. C2 (40x50x40 base, Re_tau ~393 expected; 60x76x60 refined ~398) is now LIKELY TO FAIL B.3b(a) on U+; C1 (40x50x48 ~397 -> 60x76x72 ~398) is a coin flip on U+ as well as on u'+. Rules and candidate set unchanged.
- 2026-12-13 06:52 UTC orch: orch 06:45 UTC: statistic DECIDED by Aniruddh = face (native-location) variances, all 3 normal components (VVF required). Hold until #111 with VVF merges; then update the pre-registration (face judges C1 and C2; coarsest passing all gates adopted, else 60x76x90; per-gate predictions) and send to orch before any run.
- 2026-12-13 07:11 UTC aniruddh: PRE-REGISTRATION v2 (2026-12-13 ~07:25 UTC, before any A-036 run; supersedes the draft's statistic line and predictions; candidates, meshes and recipe unchanged).
(1) STATISTIC (Aniruddh's decision via orch, 06:45 UTC): the face statistic judges BOTH candidates: u, v, w each from its own faces (v at its y-faces, vv profile interpolated linearly to the centres; uv as profile.csv), i.e. profile_face*.csv of main 8a5bd56 (#111). U+, uv+ and Re_tau are the same in both files. Every quantity is also reported with the centre statistic (profile.csv) side by side, and in the DNS's u_tau as secondary (not claimed). Normalisation for every verdict: each code's own u_tau (the gate). The bar is unchanged (pimpleFoam 40x50x30 eps + 0.01).
(2) SELECTION RULE (orch): the coarsest candidate that passes everything (B.1 at the base; B.3b(a) and (b) for base -> refined; the 590 hold-out on the refined mesh's 590 grid, judged against the absolute 395 bar) is adopted. C2 (40x50x40, 80k cells) is coarser than C1 (40x50x48, 96k). If neither passes, 60x76x90 stays. No third mesh without a new pre-registration.
(3) BUILD/RECIPE: main 8a5bd56 as is (sgs.wale_simd default true), the v4/v6 acc keys (mg, 2 fixed mixed cycles), cfl 1, np 3 on lab-2 P-cores; from laminar, >= 5000 time units discarded (395) / >= 3000 (590), then a window of >= 20 eddy turnovers, statistics every 7 steps; grids from make_grid.py (395) and grid_policy.py --re 590 --nz395 48 / 40 (590). evaluated with compare.py on profile_face.csv (+ halves) and on profile.csv, and with bench/score.py manifests (one per candidate, face files).
(4) PREDICTIONS per gate (face, own u_tau; results/o019/a036_predict.py: linear in nz between measured meshes, inputs o019-vvf-identity-lab-12900k-2 and o019-x45-exploratory-lab-12900k-2; 60x76x45's VVF estimated from 60x76x90's face/centre ratio):
 C1 40x50x48 (Re_tau ~397) -> 60x76x72 (~398):
  - B.1 base: PASS, binding w'+ eps+2s ~0.111 vs 0.1447 (margin ~0.03); others margin >= 0.04.
  - B.3b(a): U+ +0.0015 / tol 0.003-0.005 -> COIN FLIP leaning pass (our Re_tau run-to-run scatter ~+-1 moves U+ eps by ~+-0.0025); u'+ +0.004 / 0.018 PASS (risk: if u'+ falls with nz as steeply as w'+, the base is ~0.05 and the diff ~+0.017, borderline); v'+, w'+, uv+ improve: PASS.
  - B.3b(b) refined vs bar: PASS on all (w'+ ~0.084).
  - 590 hold-out (60x76x72 at 590, same wall-unit spacing as the base): likely PASS; w'+ ~0.09-0.11 + 2s vs 0.1447; U+ ~0.07 (590 runs ~7 % high in Re_tau) vs 0.115.
  - P(adopted) ~0.6.
 C2 40x50x40 (Re_tau ~394) -> 60x76x60 (~398):
  - B.1 base: PASS, binding w'+ eps+2s ~0.132 vs 0.1447 (margin ~0.013).
  - B.3b(a): U+ +0.0092 / 0.0049 -> LIKELY FAIL (the Re_tau rise, as in 40x50x30 -> 60x76x45); u'+ -0.006 PASS; v'+, w'+, uv+ PASS.
  - B.3b(b): PASS (w'+ ~0.097).
  - 590 hold-out: likely PASS with a thin w'+ margin (~0.01-0.02).
  - P(adopted) ~0.2.
 Expected outcome: C2 fails on U+ in B.3b(a); C1 adopted with probability ~0.6 (cell ratio 6.84 -> 1.60 if so); otherwise 60x76x90 stays.
(5) Both candidates run in full whatever the first one shows; every gate and every quantity reported; no reuse of gate records. If one is adopted, a new scorecard (its own pre-registration) times the solver on the new accuracy mesh. Runs start only after orch's OK on this v2.
- 2026-12-13 07:19 UTC aniruddh: Pre-run amendment (before any run): np 4 for every run (2 lanes x 4 P-cores on lab-2), because np 3 has no valid multigrid grid for 40x50x40 (Nx % px, Nz % pz must be 0). Spin-up in chunks until t >= 5000 (395) / 3000 (590) exactly; windows 3200 / 2000 time units. Job 352-X-a036-m2.sh ready, not queued; waits for orch's OK on v2.
- 2026-12-13 07:22 UTC orch: orch 07:28 UTC: pre-registration v2 + pre-run amendment (np 4; 590 hold-out on the base's 590 grid) APPROVED. Run job 352 on lab-2 as described. Both candidates in full; every gate and quantity reported; face statistic judges, centre and DNS-u_tau side by side (the latter not claimed).
- 2026-12-13 07:23 UTC aniruddh: orch APPROVED v2 + np 4 (07:22 UTC). Job 352 queued on lab-2 at 07:23 UTC (bundle a036 = main 75d812b). Evaluator ready: results/a036/eval_a036.py (score.py manifests per candidate x statistic; dry-run tested).
- 2026-12-13 08:30 UTC aniruddh: RESULT: a036-cell-ratio-candidates-lab-12900k-2. C1 adopted (all gates pass, face statistic; u'+ B.3b(a) margin 0.0004); C2 fails B.3b(a) U+ as predicted. Next: scorecard v7 pre-registration on C1 (orch), ledger/T-020/cell-ratio updates.
- 2026-12-13 09:03 UTC aniruddh: v7 pre-registration draft 1 in the body (stages 1-5, predictions, v9); sent to orch ~09:40 UTC. PRs: #119 wording (merged), #120 spec box_cells (DRAFT, protected), #121 OURS_STEPS harness (code). Stage-1 jobs written, NOT queued: results/a025/jobs/a037-conf.inc + 337 (d1, base), 353 (lab-2, refined), 186 (lab-4, 590); bundle results/a037.bundle (main ^4ce3d82; solvers/ == 75d812b); eval results/a037/eval_a037.py (= eval_a036 with C1 only; reproduces A-036's C1 verdicts on realisation 1).
- 2026-12-13 09:11 UTC orch: orch 09:15 UTC: v7 pre-registration draft 1 APPROVED as written (stages 1-5, predictions, manifest = confirmation runs as gates, realisation 1 in notes). Stage 1 may run now (d1/lab-2/lab-4, run.noise 0.29, one draw). #121 merged; #120 approved in scope, merge only after stage 1 PASS (record name filled + SPEC-CHANGE line), else close.
- 2026-12-13 09:25 UTC aniruddh: Stage 1 queued after orch's approval (09:11 UTC): jobs 337 (d1), 353 (lab-2), 186 (lab-4); outputs results/a037/ on each host.
- 2026-12-13 09:30 UTC aniruddh: Stage 1: d1 job 337 (C1-395b, run.noise 0.29 verified in run.json) done 09:28:37 UTC: spin-up 2 chunks to t 5354.94, window t 5354.94 -> 8039.07 (9454 steps, 2684 units ~ 21 eddy turnovers at u_tau 0.0079; job 352's dt_last rule), mean dt 0.28391. ctest 12/12. Cosmetic: the job's final run.noise echo line raised KeyError (flat config keys); the value is in run.json. Waiting on lab-2 job 353 (refined) and lab-4 job 186 (590).
- 2026-12-13 10:14 UTC aniruddh: Stage 1 PASS: a036-c1-confirmation-noise029. #120 ready (record filled). Step 0 queued 10:2x UTC: d1 job 338, lab-4 job 187 (results/a037s0-{d1,m4}). Timing waits for orch's check of step 0.
- 2026-12-13 10:14 UTC aniruddh: Time correction: step 0 started 10:13 UTC (d1 job 338) / 10:14 UTC (lab-4 job 187), per the runner logs.
- 2026-12-13 10:17 UTC aniruddh: Step 0 done: a036-v7-step0-lab-12900k (picks 1x1x1/1x1x2/1x1x4 at every size, identical d1/lab-4; v6 had 2x1x2 at np 4; predictions not revised). Sent to orch 10:17 UTC. Timing jobs 339 (d1) / 188 (lab-4) staged on the hosts, NOT queued until orch's OK. #120 awaits orch's approve+merge.
- 2026-12-13 10:34 UTC orch: orch 10:40 UTC: step 0 (a036-v7-step0-lab-12900k) VERIFIED: picks identical on d1/lab-4, all valid, span <= 1.04, x rows 40/80/160; build solvers == 75d812b; mpicount present (no all-to-alls). Timing OK: queue d1 339 + lab-4 188 as staged. Predictions stay as pre-registered (not revised for the pick change).
- 2026-12-13 10:34 UTC aniruddh: v9 calibration: lab-2 job 354 queued 10:34 UTC (results/v9cal-m2): v8c's sized-block set (b8..b96 + x22) on the 40x50x48 spacing (Ny 50), 2x1x2 np 4, mpicount, 3 rounds + short; build-a037. Orch informed.
- 2026-12-13 10:35 UTC aniruddh: Orch verified step 0 at 10:34 UTC. Timing queued 10:35 UTC: d1 339, lab-4 188. When the card lands, send orch: card path, per-point actual vs predicted (both machines), controls, the x16 np 4 decomposition with measured numbers. Canonical spec sha per orch: 00b403d0ac76.
- 2026-12-13 10:41 UTC aniruddh: v9 draft (laptop, model only; NOT registered until the v7 card): results/a037/v9proj.py + v9_span.py on lab-2 job 354's calibration (results/v9cal-m2, 36 runs, done 10:38 UTC). Draft ratios strong 1e3..1e6: 12.5c 11.1c 7.1c 6.3b 4.4b 4.3l 4.8l; weak 9.2 flat (v8c: 1.41..1.84 / 1.36). Exposure 1.137 kept (disclosed).
- 2026-12-13 10:41 UTC aniruddh: lab-2 job 355 queued 10:41 UTC: ours' multigrid latency exposure on the v7 mesh (v8b's recipe: interleaved base/inj20, 5 rounds, np 4, stock 40x50x48 + x16 160x50x192, build-a037), to replace v9's carried-over 1.137.
- 2026-12-13 10:50 UTC aniruddh: lab-2 job 355 done 10:48 UTC (results/v9expo-m2): ours' mg latency exposure on 40x50x48 = 1.108 (stock, 5 rounds 1.105-1.127; x16 1.048), vs v8b's 1.137 on 60x76x90. v9 keeps 1.137 as primary (v8b's larger-stock rule), 1.108 as a sensitivity row (ratios change <= 2 %).
- 2026-12-13 11:03 UTC aniruddh: v7 timing done (10:35-11:00 UTC): records a036-v7perf-lab-12900k{,-4}. Card (laptop results/eval/scorecard-v7) NOT CLAIMABLE: one point, d1 stock np4 spread 5.7 % > 5 %. Headline x16 np4 15.39x / 15.93x (pred 11.9/12.2: missed, 88.8 vs 115.1 ms). Controls -0.25 % / +0.19 %. Proposed to orch (11:02 UTC), before any re-run: ONE re-time of d1 stock (job 340 staged, not queued), pass -> replaces d1 stock record, fail -> NOT CLAIMABLE as measured.
- 2026-12-13 11:51 UTC aniruddh: 11:51 UTC: job 340 (d1 stock re-time, VARIANT mgf2m7r, COOL=1 per orch 11:44) queued on d1; d1 idle, package 33 C at queue time. Script md5 8bb5dc45. Output results/a037retime-d1 + wt-a037b/results/bench/perf-aniruddh-lab-12900k-m40x50x48-mgf2m7r. Rule fixed before the run: pass -> replaces d1 stock; fail -> NOT CLAIMABLE as measured; no second re-time.
- 2026-12-13 12:07 UTC aniruddh: 12:2x UTC: job 340 PASS (spread 0.35/2.15/1.50 %); final card scorecard-v7-a036 CLAIMABLE 15.39x d1 / 15.93x lab-4; re-time record a036-v7-retime-d1-lab-12900k; orch messaged. Next: ledger §1 v7 row, T-020 headline, v9 draft.
- 2026-12-13 12:07 UTC aniruddh: Correction to the previous note's time: it was 12:07 UTC, not '12:2x'.
- 2026-12-13 12:26 UTC aniruddh: 12:27 UTC: harness thermal-precondition branch aniruddh/O-018-perf-thermal (a0b304c: bench/thermal.sh + perf_channel395.sh COOL_C/COOL_WAIT, state per series); validation job 356 queued on lab-2 (short series of both codes, VARIANT thermtest, not for any card). PR after it passes.
- 2026-12-14 00:21 UTC aniruddh: claimed -> review -- Housekeeping 2026-12-14: the work is done. C1 (40x50x48) went through every gate unchanged and became scorecard v7 (scorecard-v7-a036, CLAIMABLE 15.39x / 15.93x, replicated), with the v7 refinement disclosure (4 of 5 realisations; c1-r4-r5-realisations). Nothing open on my side. orch: please close (done) or say what remains.
- 2026-12-14 05:09 UTC orch: review -> done -- orch sign-off sweep 14 Dec: all PRs merged; outcome recorded

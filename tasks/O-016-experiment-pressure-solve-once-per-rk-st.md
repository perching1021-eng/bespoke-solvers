---
id: O-016
title: Experiment: pressure solve once per RK step (Le & Moin), time.pressure_stages=all|last (card pressure-once-per-rk-step)
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src/case
depends: []
created: 2026-12-12 by orch
updated: 2026-12-12
---

## Goal
Experiment for card `kb/techniques/pressure-once-per-rk-step.md` (Le & Moin 1991): solve the Poisson equation and project only at the
final RK3 stage, using the previous step's pressure gradient at stages 1–2. Queued by **Aniruddh's decision 2026-12-12 (option a: cut the
all-to-all traffic)**, after scorecard v2 projected ours at 0.31–0.77x (strong) / 0.45–0.70x (weak) at $10^3$–$10^5$ ranks, bandwidth-bound
by the 12 all-to-alls per step (record `scorecard-v2-o014`, PROJECTED, network ASSUMED). This removes 8 of the 12 all-to-alls.

## The one change
Runtime key `time.pressure_stages = all|last` (default **all**). With `last`, stages 1–2 skip `project` and add $-\Delta t\,\alpha_k\nabla p^{n}$
explicitly. Compare the card's variants (a) stale $\nabla p$ and (c) extrapolated $2p^n - p^{n-1}$; (b) only if cheap. Keep the flow-rate
forcing exact at the end of the step. Rule 10: runtime config, portable code.

## Projection first (before building)
`bench/model` with the all-to-all count 12 → 4 per step (and, separately, the combinations with O-015's halved bytes and A-004's removed
y-transposes), ours at $10^3$–$10^5$ ranks, strong and weak, PROJECTED. Build only if the projected gain at $10^4$ ranks is ≥ 10 %.

## Accuracy check (the real risk)
Scorecard mesh 60x76x90, same spin-up restart and window as `o009-ours-60x76x90-v1`, same $\Delta t$ policy (time.cfl 1.0): every
ε_q within 2σ_comb of the `all` run AND the ADR-0003 gate passes. If adopted for a scorecard, the hold-out (590) and the refinement
run (90x114x135) must be re-run with the same setting: a scorecard mixes no settings. `solver_golden` stays on `all`; add one short
test that `last` keeps the end-of-step divergence at round-off.

## Measurement
`--mpicount`: all-to-alls per step must drop 12 → 4 exactly. Desktop time: `poisson`/`transpose` timers (reported; not the adoption
criterion, rule 10). Then the projection with the measured counts.

## Adopted / rejected
Adopted if accuracy holds as above AND the projected gain at $10^4$ ranks is ≥ 10 %. Update the card's Status and the shortlist.

## Notes log
- 2026-12-12 12:15 UTC orch: created
- 2026-12-12 12:23 UTC aniruddh: claimed
- 2026-12-12 12:36 UTC aniruddh: Step 1 done: records o016-projection-a2a-options (table), -requirement-ge1, -asymptote. Gain at 1e4 strong: O-016 +34 % strict / +73 % ASSUMED, O-015 +21 %, A-004 <= +20 %. Nothing on 60x76x90 reaches 1; every scenario decays with p (x-pencil layout). Proposed y-pencil layout + bench/model option to orch.
- 2026-12-12 13:36 UTC aniruddh: Deferred behind O-017 (orch 13:33Z, Aniruddh's order): build after the O-017 recommendation, or in gaps while O-017 waits. Stays claimed.
- 2026-12-12 15:01 UTC aniruddh: Build on branch aniruddh/O-016-pressure-once: time.pressure_stages=all|last, time.pressure_guess=previous|extrapolated|zero; ctest 12/12 incl. new test_m3 last (1 projection/step, div<1e-12 every step, layout independent). Finding: extrapolated guess is only conditionally stable (stock mesh: blows up at dt 0.3/CFL~0.85, stable at 0.15). A/B running on the laptop: results/o016/ab.sh (pid 195999, log results/o016/ab.log), previous + zero from o009 s1 restart, same window as o009-ours-60x76x90-v1; ~25 min.
- 2026-12-12 15:12 UTC aniruddh: A/B moved off the laptop (Aniruddh: no computational runs there): lab-12900k-2 queue 225-X-o016-ab-m2 (outputs ~/bespoke-solvers/results/o016/ab-{previous,zero,all} there), then 230-X-o016-timers-m2 (results/o016-timers). Records so far: o016-mpicount-all/-last (12 -> 4 a2a, 10 -> 6 halo exchanges). Extrapolated guess rejected (unstable at production CFL).
- 2026-12-12 15:12 UTC aniruddh: claimed -> review -- PR #56 (code; default all). A/B verdict pending on lab-2 (225-X, ETA ~16:15Z); will be pushed to the PR with the card/shortlist update.
- 2026-12-12 16:34 UTC aniruddh: CFL-0.5 pair (all + last/previous, 37846 steps, same restart/window) moved from lab-2's queue to idle d1: job 240-X-o016-cfl05-d1 started 16:33Z, outputs ~/bespoke-solvers/results/o016/cfl05-{all,previous} on d1, ETA ~16:55Z. Timer job 230-X still on lab-2 (stock: last -22 % at np1, -29 % at np4).
- 2026-12-12 17:44 UTC orch: review -> done -- orch sign-off: not adopted. last@CFL1 is a time-splitting error; largest accurate CFL ~0.6 gives no gain at matched accuracy (PROJECTED per-simulated-time, records o016-cfl-scan-m60x76x90, o016-timers-*). Default stays all; last stays a runtime option.

---
id: A-029
title: Scorecard v5: A-026 + A-028 (main b428d5a), run.dims auto with the node's alpha/beta as machine config, d1 + lab-4
status: done
owner: aniruddh
phase: p1f
module: bench
depends: [A-028]
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

## Goal
Scorecard v5 is the shipped code after A-026 and A-028, with `run.dims auto` given the node's own network constants as machine
configuration (orch, 2026-12-13 02:56 UTC; rule 10). It is replicated on d1 and lab-4, like v4.

## Why
- v4 (`scorecard-v4-a025`, CLAIMABLE 1.43×, replicated) timed stock and x4 at np 4 on 4x1x1. That is the old span filter's pick, and
  it is measured 3 % and 10 % slower than 2x1x2 (`a027-blockshape-lab-12900k-4`).
- A-026 (`a026-mg-fuse-lab-12900k-2`) fuses passes in the mixed outer loop.
- v5 times what main now ships.

## Pre-registration (drafted by aniruddh's agent 2026-12-13 ~03:20 UTC; orch reviews it before any timed job)

**Build.**
- main b428d5a, or a later main whose `solvers/` tree is identical.
- Against v4's build a43b709, `solvers/` differs only by:
  - A-026, bitwise identical on 6 paths (np 1 and 4, mixed and FP64);
  - A-028, which changes only the grid choice (fixed-grid restart identity on 2x1x2 and 4x1x1, `a028-checks-lab-12900k-2`).

**Keys** (gates and timing): v4's keys plus the machine configuration below.
- v4's keys: `poisson.solver=mg`, `mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`, `mg_precision=mixed`, `time.cfl=1.0`, `run.dims=auto`.
- Machine configuration, the same for both desktops (same model, i9-12900K):
  - `run.grid_beta_s_per_byte = 4.7e-10`. Derivation: 8 P-core ranks per node / (33.8 GB/s, the 8-core triad bandwidth of
    `t008-triad-lab-12900k`, / 2 for the shared-memory copy in and out). This is GridModel's own definition (ranks per node / node
    bandwidth) applied to the desktop.
  - `run.grid_alpha_s = 5e-7`: the model's intra-node latency (`alpha_intra_s`, ASSUMED; not measured on the desktops).
  - Not changed: `run.grid_mg_*` (A-028's defaults, fitted on lab-4).
- **The picks do not depend on the exact values.** The Python port of the chooser gives the same pick at every point below for β from
  4e-11 to 1e-9 s/B (25×) and α from 0.5 to 2 µs.

**Picks** (from the Python port; confirmed on both machines by the untimed job below before any timing):

| point | v4 grid (span filter) | v5 grid (auto, node α/β) | evidence for the change |
|---|---|---|---|
| stock np 1 / 2 | 1x1x1 / 2x1x1 | 1x1x1 / 2x1x1 | unchanged |
| **stock np 4** | 4x1x1 | **2x1x2** | 2x1x2 3 % faster (a027) |
| **x4 np 2** | 2x1x1 | **1x1x2** | **the model's one miss: 1x1x2 measured 1.7–2.0 % slower** (a028 gridpairs). Pre-registered as an expected small loss |
| **x4 np 4** | 4x1x1 | **2x1x2** | 2x1x2 10 % faster (a027) |
| x16 np 1 / 2 / 4 | 1x1x1 / 1x1x2 / 2x1x2 | same | unchanged; **the headline's grid is unchanged** |
| gate acc, 60x76x90 np 3 | 1x1x3 | 1x1x3 | unchanged |
| gates ref2 and h590, 90x114x135 np 5 | 1x1x5 | 1x1x5 | unchanged |

**Step 0, untimed, both machines** (before any timing):
- 3-step runs print the auto pick at all 9 timing points and the 3 gate configurations. Any pick other than the table stops the card,
  and the table goes back to orch.
- Restart identity, v5 build vs v4 build (a43b709), 100 steps, on each gate configuration: acc 60x76x90 np 3 on 1x1x3 from the scorecard
  restart; 90x114x135 np 5 on 1x1x5.

**Gates.**
- If step 0's identity holds on every gate configuration, **v4's gate records are reused unchanged**: the same grids and a bitwise-identical
  build give the same fields. The records are `a025-v4-acc-60x76x90-lab-12900k-2`, `a025-v4-ref2-90x114x135-lab-12900k-2` and
  `a025-v4-h590-90x114x135-lab-12900k`.
- If identity fails on a gate, that gate is rerun with v4's recipe (lab-2 job 341, d1 job 328).

**Timing.**
- stock / x4 / x16 at np 1, 2, 4, 5 repeats, with `VARIANT=mgf2m5`. The harness and procedure are v4's (d1 job 327, lab-4 job 166).
- Against the same pimpleFoam series as v4: d1's v2 series, and lab-4's job 210.
- Both machines must be idle (load < 1.0).

**Manifest.**
- v4's `build_manifest.py`, with the new timing records and the gate records above.
- The spec is unchanged.
- `dt.ours` is the acc run's mean $\Delta t$ (v4's, if the gates are reused).

**Headline.**
- x16 at the largest common np. Quote whatever the card shows.
- Since the x16 grids are unchanged, the x16 change is A-026 alone. The stock and x4 np 4 points change by grid as well.

## Done when
- The card is registered and reported to orch, whatever the verdict.
- The ledger §1 and T-020 are updated, with v4 kept beside v5.

## Notes log
- 2026-12-13 03:00 UTC aniruddh: created
- 2026-12-13 03:01 UTC aniruddh: claimed
- 2026-12-13 03:03 UTC aniruddh: Step 0 queued (untimed): d1 job 333 (picks at 9 timing points + h590 identity/pick), lab-2 job 344 (acc + ref2 identity/picks), lab-4 job 178 (picks). Outputs results/a029s0-{d1,m2,m4}. Bundles a029-d1/-m4 (main 4a55a18, solvers = b428d5a). Timing waits for orch's review of the pre-registration.
- 2026-12-13 03:18 UTC orch: orch 03:20 UTC: pre-registration APPROVED with one addition: a pimpleFoam control (x16 np 4, 3 repeats before + 3 after ours' series, per machine); if its median is outside +-3 % of the reused series value, re-time that machine's pimpleFoam series in the same session and use it. Step 0 verified (picks exact, gates IDENTICAL).
- 2026-12-13 03:28 UTC aniruddh: Orch APPROVED the pre-registration (03:18Z) with the pimpleFoam control: x16 np 4, v4 recipe, 3 repeats before + 3 after ours' series; median of 6 within +-3 % of the series value used (d1 0.96316, lab-4 0.95684 s/step) or the machine's whole pimpleFoam series is re-timed in the same session (automated in the jobs). Timing queued: d1 job 334, lab-4 job 179 (outputs results/a029perf-{d1,m4}, ours under wt-a029/results/bench/perf-*-mgf2m5).
- 2026-12-13 04:06 UTC aniruddh: claimed -> review -- scorecard-v5-a029 CLAIMABLE 1.51x d1 / 1.54x lab-4; perf records a029-v5perf-lab-12900k{,-4}; controls stand; attribution in the record notes; reported to orch
- 2026-12-13 04:22 UTC orch: review -> done -- scorecard-v5-a029 verified by orch: spec sha 97270f69751e (canonical) = main; gates byte-identical to v4 (reused per step 0); CLAIMABLE 1.51x d1 / 1.54x lab-4, replication PASS 2 %; picks as pre-registered; pimpleFoam controls -0.33 % / -0.14 % (series stand); solvers tree 9a2a83e = b428d5a = main

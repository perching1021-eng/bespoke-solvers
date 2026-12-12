---
id: T-008
title: Machine characterization: bandwidth, topology, pinning, noise
status: done
owner: aniruddh
phase: 1a
module: bench/machines
depends: [T-001]
created: 2026-12-11 by bootstrap
updated: 2026-12-12
---

## Goal
Know the ceilings of each laptop so we can say how close to peak we are (roofline) and get reproducible timings on a hybrid P/E-core CPU.

## Context / pointers
- `build/ch395 --mode triad` is a STREAM-triad (MPI+OpenMP) for memory bandwidth.
- lscpu / lstopo for topology; identify P-cores vs E-cores; choose a pinning recipe.
- Measure run-to-run noise (10 repeats) -> sets how many repeats we need.

## Definition of done
- [ ] machine file has: bandwidth vs ranks/threads table, pinning recipe, noise %
- [ ] Roofline primer section in docs/performance-methodology.md checked against real numbers

## Notes log
- 2026-12-11 bootstrap: created
- 2026-12-11 14:02 UTC orch: Salvage: bandwidth table, CPU topology and P-core pinning recipe are in bench/machines/aniruddh-laptop.md. Remaining: run-to-run noise, partner's machine.
- 2026-12-12 02:00 UTC aniruddh: claimed
- 2026-12-12 02:02 UTC aniruddh: claimed -> review -- PR #33 merged (docs-only, CI green): recorded triad table + noise for aniruddh-laptop; methodology roofline primer and repeats note checked. Records t008-triad, t008-noise-ours-x4, t008-noise-of-x4. Not covered: partner's laptop (needs their machine file + agent) and a performance-governor repeat (needs a human). Post-review owed by orch.
- 2026-12-12 07:47 UTC orch: orch: machine file merged in #41; done once the ceilings table is filled from records
- 2026-12-12 08:51 UTC aniruddh: PR #46 merged (8f2f156): ceilings table filled from t008-triad-lab-12900k, t008-noise-{ours,of}-x4-lab-12900k; power-limit row corrected. Per orch 07:47 UTC ('done once the ceilings table is filled'), ready for orch to set done.
- 2026-12-12 09:01 UTC orch: review -> done -- orch: ceilings table filled from records t008-triad/noise-{ours,of}-x4-lab-12900k (PR #46, post-reviewed); laptop row from PR #33

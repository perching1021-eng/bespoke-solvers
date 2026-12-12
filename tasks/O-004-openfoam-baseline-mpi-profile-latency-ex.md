---
id: O-004
title: OpenFOAM baseline: MPI profile + latency exposure at stock/x4/x16 sizes
status: done
owner: aniruddh
phase: 1a
module: bench
depends: [T-002]
created: 2026-12-11 by orch
updated: 2026-12-12
---

## Goal
The OpenFOAM baseline's measured communication profile and latency exposure, at the stock size and at the ×4/×16 replicated sizes. This is the comparison point for every design decision about communication (feeds T-005, T-011, T-019).

## Context / pointers
- `make -C bench/mpicount`, then `bench/run_scaling.py --parser openfoam --mpicount --cells <N> ...`. Repeat with `--inject-us 20`.
- Replicated sizes: edit the blockMeshDict copy (x and z lengths and cell counts ×2/×4). Add a `REPLICATE` option to `run_baseline.sh`.
- Check that the LD_PRELOAD shim sees OpenFOAM's MPI calls (`mpicount.json` lists `Allreduce` etc.). If OpenFOAM's MPI is statically linked or a different MPI, rebuild the shim with that MPI's `mpicc`.

## Definition of done
- [ ] run records for stock/x4/x16 with --mpicount, and one injected-latency record
- [ ] a short note: collectives per step (how many come from the pressure solver?), messages per step, latency exposure

## Notes log
- 2026-12-11 13:16 UTC orch: created
- 2026-12-11 14:02 UTC orch: Salvage: previous attempt measured pimpleFoam 394.5 Allreduce, 1857 Isend, 619 Waitall per step (60k, 4 ranks) with the old counter (kb/solvers/openfoam.md section 9). Re-measure with bench/mpicount after O-008.
- 2026-12-11 21:31 UTC aniruddh: claimed
- 2026-12-11 21:32 UTC aniruddh: Series running (aniruddh): results/o004/run.sh (PID 953504), log results/o004/run.log, tree results/wt-t018 (run_baseline SIZE from PR #23). Both codes, stock/x4/x16, np 4, --mpicount (3 repeats long + 1 short run for start-up cancelling), +20 us injected at x16. Fixed on PR #23: run_scaling passed a relative MPICOUNT_DIR, so OpenFOAM's mpicount.json was lost (run_baseline cds into the case). Smoke: pimpleFoam stock np4 = ~394 Allreduce, 1859 Isend, 620 Waitall per step (matches the salvage).
- 2026-12-11 21:47 UTC aniruddh: claimed -> review -- Record o004-mpi-profile (16 mpicount records, start-up cancelled). kb note PR #27 (docs, auto-merge). OF 386-413 Allreduce + 1822-2379 Isend per step, exposure ~1; ours 4 Allreduce + 12 all-to-alls + 50 halo msgs, exposure 1.04 (stock). Needs PR #23 (MPICOUNT_DIR fix).
- 2026-12-11 21:58 UTC aniruddh: Protected follow-up PR #28 (needs orch's approval): score.py 'comm' manifest key + spec codes.ours from the code (pencils: n^0.5, sqrt(p) all-to-all partners).
- 2026-12-12 02:06 UTC orch: review -> done -- orch review 2026-12-12: approved (see message 'All pending reviews done')

# Run: o004-mpi-profile (O-004)

**Question:** how much communication per step do the two codes do on 4 ranks at the stock, x4 and x16 sizes, and how much of an
injected network latency ends up on the critical path (ADR-0007 D.8, D.9)?

**Setup:**
- `results/o004/run.sh` and `run-stock-inj.sh`, in tree `results/wt-t018` (main + #18 + #20 + #23).
- `bench/run_scaling.py --mpicount` (PMPI shim; PR #23 fixes `MPICOUNT_DIR` so it works for OpenFOAM), np 4 on P-cores, 1 thread.
- Both codes use the same settings as the T-018 perf series.
- Per-step counts cancel start-up by differencing a long and a short run: $(N_\text{long} - N_\text{short})/(n_\text{long} - n_\text{short})$.
  The long runs have 3 repeats.
- Latency: `--inject-us 20` (the shim adds 20 µs per message, $\alpha\lceil\log_2 P\rceil$ per collective, $\alpha(P-1)$ per all-to-all).
  Exposure = (extra step time) / (injected delay per step per rank).
- `records/*.json` are the 16 `run_scaling` records.

**Result:** see `tables.md`.
- **pimpleFoam:**
  - 386 / 405 / 413 Allreduce per step (stock / x4 / x16), about 99 % of its collectives. The count grows with size. The likely source is the
    linear solvers' residual norms and GAMG's coarse levels, but that attribution is not measured here (it needs a call-site
    profile).
  - 1822–2379 Isend per step.
  - MPI time is 9 %, 4 % and 3 % of a step.
- **Ours:**
  - exactly 4 Allreduce per step (3 flow-rate corrections + 1 CFL check), 12 all-to-alls (4 transposes x 3 RK stages) and 50 halo
    messages;
  - MPI time is 9 % of a step at every size.
- **Latency exposure:** pimpleFoam 1.01 (stock) and 0.94 (x16); ours 1.04 (stock).
  - Ours at x16 reads 2.34, but its injected delay is only 1.4 ms on a 241 ms step (0.6 %, about the repeat spread). It is
    noise-dominated and not usable.
  - Both codes are therefore fully latency-exposed: no overlap.

**Conclusion:**
- At the target, latency per step is driven by message and collective counts: pimpleFoam does about 100x more blocking collectives
  per step than ours.
- Our 12 all-to-alls are the term to watch at scale (A-003, node-aware all-to-all).
- These are counts and exposures, not a speedup. Projections need `score.py` to take these profile records: they are not in the
  perf manifest, because the timing records are deliberately taken without the shim.

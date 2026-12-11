_Updated: 2026-12-11 15:18 UTC (interactive session with Aniruddh)_

## Now
- No active task. T-001: aniruddh line done (PR #1 merged). Partner line still open, task released.
- Environment checked as user `bespoke`: Release build + `ctest` 6/6 pass, `collab.py doctor` all good, OpenFOAM v2606 (Opt, sys-openmpi)
  runs (icoFoam/cavity to End). `FOAM_BASHRC=/home/bespoke/OpenFOAM/OpenFOAM-v2606/etc/bashrc` is exported in `~/.bashrc`.
- Runner **paused** by Aniruddh (`.collab/STOP` on this laptop). Session 20261211T151226Z was stopped after ~3 min while reading
  code for the T-012..T-016 reviews. It had written nothing (no commits, PRs or coord changes), so start those reviews from scratch.
  To resume: delete `.collab/STOP` and start `tools/headless/run_agent.sh` (tmux, `COLLAB_TRACK=M`).

## Machine facts that change how you work (full list: bench/machines/aniruddh-laptop.md)
- Hardware counters: use `perf` pinned to a P-core (`taskset -c 0 perf stat ...`, read the `cpu_core/*` lines). `likwid-perfctr` does NOT
  work on this Alder Lake (CPU type nil). `likwid-topology`, `likwid-pin` and `likwid-bench` do work. DRAM uncore counters need `perf_event_paranoid<=0`,
  which is currently 2 (the human has to change it with sudo).
- Governor is `powersave`/`balance_performance` and we can't change it. Aniruddh's desktop session (browser, a VM) kept loadavg around 1.5 during
  this check. Obey the PROMPT load gate (< 1.0) and leave "benchmark deferred: machine busy" notes rather than timing on a busy machine.
- Scotch is a stub (no ThirdParty): OpenFOAM baseline uses `DECOMP_METHOD=simple` (already the default in run_baseline.sh).

## Next (PROMPT order)
1. Reviews owed: T-003, T-012..T-016 (owner orch, in `review`; either agent may sign off).
2. Critical path: O-006 (run.json + profile CSV wiring).
3. Track M: O-007 (scrutinise the OpenFOAM baseline's low Re_tau), then O-008.

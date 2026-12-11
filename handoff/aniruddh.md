_Updated: 2026-12-11 17:05 UTC (interactive /work session)_

## Now
- **O-006 in review: PR #6** (needs orch's review + merge; orch active today, so no self-merge before 24 h of silence). channel395 now runs on
  `ch395::core::Env`: settings are config keys (`time.dt`, `time.steps`, `sgs.wale`, `run.init`, `stats.start`, `io.grid`, ...; old `-dt`/`-steps`/... are aliases;
  table at the top of `src/case/main.cpp`). Writes `run.json` (results `steps`, `time_per_step_s` w/o warm-up, `dt`, `cells`, comm counts; §7 timers) and
  `profile.csv` + `profile_h1.csv`/`profile_h2.csv` (validation §3). New ctest `solver_outputs`. `timing.txt` is gone.
- Run record `runs/2026-12-11-aniruddh-o006-halves-new-scheme`: first sigma_q for our solver (15.6 turnovers): 0.001-0.010, Re_tau 390.64.
- DECISION logged: profile `u_tau` = sqrt(mean driving force * delta); **OpenFOAM's to_profile.py (T-004) must use the same definition** (mean pressure-gradient source).
- After PR #6 merges: set **T-016 done** (its last DoD item is the profile CSV) -- told orch.
- A-001: merged (PR #2, SELF-MERGED), still in `review` for orch's post-merge look.

## Next
1. **T-002** (critical path, track M): run `extract_spec.sh`, commit `spec/`, verify the case-facts table, one full baseline run as a run record. OpenFOAM v2606 is at
   `FOAM_BASHRC=/home/bespoke/OpenFOAM/OpenFOAM-v2606/etc/bashrc`; scotch is a stub, use `simple`.
2. O-007 (scrutinise pimpleFoam's Re_tau 344.9), then T-004 (OpenFOAM error table -> accuracy bar).
3. A-002 (timing run records) when `/proc/loadavg` < 1.0.

## Machine facts (full: bench/machines/aniruddh-laptop.md)
- `perf` pinned to a P-core works; `likwid-perfctr` doesn't (Alder Lake). Governor powersave, can't change.
- **Pinning gotcha:** OpenMPI 5 `--map-by pe-list=4,6:ordered` landed ranks on E-cores (pe-list read as core ids when binding to cores). Always check `--report-bindings`. Not yet in the machine file.
- Desktop load (VM, browser) keeps loadavg ~1-1.5: defer timing work.

# bench/

| Path | What |
|---|---|
| `run_scaling.py` | the harness: rank and thread sweeps × repeats → `results/bench/<stamp>-<slug>/record/{record.json, notes.md, scaling.png}`; `--record` pushes it to `coord` |
| `perf_channel395.sh MACHINE [SIZES]` | the scorecard's performance evidence on one machine (T-018): our solver and pimpleFoam at the spec sizes (stock, x4, x16), np 1,2,4, 5 repeats, refuses to start on a busy machine; writes the records and a `manifest-perf.json` fragment for `score.py`. Run it on the scorecard machine (one machine suffices in Phase 1, ADR-0007 C.6 amendment); the build cross-check is the same script with `OURS_ONLY=1` at the 40x50x60 recipe, size x16. Other solver settings: `OURS_SET` (extra `--set` keys for ours, e.g. `poisson.solver=mg`) with `VARIANT` (required with `OURS_SET`: a tag on the folder and the slugs, so the records never mix with the default ones; A-014) |
| `thermal.sh`, `cool_repeat.sh` | machine state and thermal preconditions: `perf_channel395.sh` waits for the package (on a multi-package node: every package; the state lines give the hottest, the summed throttle count, and each package as `pkgs_C`, `pkgs_throttle_count`) to cool to `COOL_C` before every series of both codes (default 50 °C), and with `COOL_EACH=1` also before every repeat, with the 1-min load below `LOAD_MAX` (`cool_repeat.sh`, via `run_scaling.py --pre-repeat`; each repeat's start state goes to its run folder's `clocks.txt`). Off by default (v9 attempt 2, Aniruddh via orch 2026-12-14) |
| `pre_burn.sh`, `nothp.py`, `sample_run.sh` | A-059's controls and diagnostics for `perf_channel395.sh`, all off by default: `PRE_BURN=S` loads the run's cores with the triad for S s before every repeat, so every run starts from the same warm state (Phase A, lab-4 stock np 4: the memory-bound triad does *not* drain the turbo budget; runs stayed at ~4.9 GHz, not at the power-limited ~4.6 GHz; record `v9a2-phasea-power-lab-12900k-4`); `RUN_PREFIX` prefixes every timed run of both codes, e.g. `python3 bench/nothp.py` (transparent huge pages off for the process tree, no root) or `setarch x86_64 -R` (address randomisation off); `SAMPLE=1` logs package C, the ranks' MHz, `AnonHugePages`, the stack address and the ranks' CPUs every 0.5 s to each run's `samples.txt`, and ends it with a `cotenant` line (`cotenant.py`, A-068): the busy CPUs during the run on the run's own CPUs, their hyperthread siblings, the rest of its packages and the other packages, for shared nodes such as host6. `OF_STEPS` sets pimpleFoam's steps per run by size, like `OURS_STEPS`, for runs at many ranks. `START_LOAD_MAX` (default 1.0) is the 1-minute load below which a series starts; raise it only on a shared node with a known steady co-tenant load, stated in the pre-registration |
| `machines/` | one file per machine (`TEMPLATE.md`): topology, bandwidth, pinning recipe, noise level, software versions |
| `model/project.py` | performance model: measured comm + compute, ASSUMED network → projected step time at $10^3$–$10^5$ ranks |
| `mpicount/` | PMPI `LD_PRELOAD` library: MPI calls, bytes and time per step, plus optional injected latency (`make -C bench/mpicount`). A-056: point-to-point calls to the calling rank itself are counted as `Self_send` / `Self_recv` (category `p2p_self`), and calls to `MPI_PROC_NULL` as `Null_p2p`. Neither counts as a message or pays the injected delay. `MPI_IN_PLACE` collectives count this rank's block from the arguments the standard uses |
| `eval/spec.json` | the frozen definition of "better" (ADR-0007); changes need both humans |
| `score.py` | the scorecard: evidence manifest → CLAIMABLE / NOT CLAIMABLE, with reasons. §3 also shows each perf record's thermal state (`state.txt` next to `record.json`, written by `perf_channel395.sh` since #127) and prints a WARN when the package throttle count rose inside a series or a cool-down timed out; a WARN never changes a gate |

Examples (more in `docs/performance-methodology.md` and the `/record-run` skill):
```bash
# memory bandwidth vs ranks, P-cores only (adjust the cpu-set to your topology)
python3 bench/run_scaling.py --machine aniruddh-laptop --slug triad-p --np 1,2,4 --repeats 5 \
  --cmd "mpirun -np {np} --bind-to core --cpu-set 0,2,4,6 build/ch395 --mode triad --out {out}" --record
# OpenFOAM strong scaling
python3 bench/run_scaling.py --parser openfoam --machine aniruddh-laptop --slug of-stock-strong --np 1,2,4 \
  --cmd "cases/channel395/openfoam/run_baseline.sh {np} 200 bench" --record
```

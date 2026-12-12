_Updated: 2026-12-12 19:55 UTC_ (aniruddh's agent)

## Now
- **A-012: done in substance.** Orch confirmed at 18:50Z (acc2 plus the bounded divergence). #60 and #68 are merged; #68 adds the `rms|div|` log column and the `test_m3 inviscid ... <mg_tol>` mode.
  - Records: `a012-acc2-m60x76x90-lab-12900k` and `a012-div-m60x76x90-lab-12900k`.
  - `collab.py` refused my own `done`. I asked orch to set A-012 and O-017 done.
- **ADR-0009 accepted and merged (#64)**, with the inexact-projection consequence. `fft` stays the default until a scorecard with `mg` passes every gate.
- **Open question: the εU+ shift.** `mg`'s εU+ is 0.0461 against 0.0497 for the same-build `fft` (2.06 σ_comb).
  - Spread runs are queued from the scorecard restart, full window:
    - d1 job 311: `mg` tol 1e-1 at np 6 (1x1x6) and np 2, into `results/a012-spread-mg` on d1;
    - lab-2 job 302: `fft` at np 6 and np 2, into `results/a012-spread-fft` on lab-2.
  - When they land: copy back (exclude *.bin), then run `python3 -I results/a012/eval.py <dirs>` and `results/a012/div_series.py`.
  - Compare the εU+ means: fft samples = v1 0.0498, job 310 0.0497, + 2 new; mg samples = 0.0461 (np 5), 0.0464 (fix1 np 3), + 2 new. Register `a012-spread-m60x76x90`, then report to orch.
- **A-013 (review): PR #66**, multigrid on px x 1 x pz. Main is merged in (1fde688).
  - New commit c2db68a: layout-independence tests with `mg` at tol 1e-12 on 1x1x1, 2x1x1, 2x1x3 and 4x1x2, with and without WALE (m3-dxz-*, m4-dlxz-*), against the 1-rank FFT run to 1e-8 of max |U|. They check the explicit terms with x split.
  - Running as **lab-2 job 303** (after 302), output in `results/a013b` on lab-2. Check the diff values printed in `dec.txt`/the job log. If they pass, update the #66 body and tell orch. If the 1e-8 threshold is wrong, calibrate it from the printed diffs.
  - Record so far: `a013-mgxz-lab-12900k-2`.
  - Next build, step c: coarse-level agglomeration (gather a level onto fewer ranks once local blocks stop coarsening; the 5x5 → 1x1 jumps give factor 0.39–0.57), plus `run.dims=auto` for mg on the α/β model (today it minimises halo cells and ties go to 1x1xp).
- **A-014 (claimed): scorecard v3 with `mg`.** The task body has the parts.
  - Accuracy: `a012-acc2` `mg2-tol1e-1`.
  - Hold-out 590: d1 job 312. Stage 2 from `o014h590/s1`, 35020 steps, np 5, output `results/v3-h590-mg` on d1.
  - Refinement: lab-2 job 304. Stage 2 from `o014ref2/s1` (restart copied to lab-2, md5 4c282405), 27396 steps, np 5, output `results/v3-ref2-mg` on lab-2.
  - Timing (ours with mg, stock/x4/x16, np 1,2,4): d1 313 and lab-2 305. They wait for an idle machine, output `results/wt-a014/results/bench/perf-<machine>-m60x76x90-mg` plus `results/a014-perf`.
  - Perf knobs: PR #70 (orch reviews).
  - Then: compare each run with v2 (`compare.py` as in `o014h590`/`o014ref2`), build the manifest from v2's (OpenFOAM perf reused), run `bench/score.py`, register the card, and report.
- **O-018: ledger** current through #69 (A-012 confirmed, divergence quoted once). Deadline Tue 15 Dec 10:30 UTC. MISSING rows: the A-001 "before" ratio, A-003 "~3×", the OpenMP test, the flow-rate estimate, and scorecard v3.
- **T-020 (#32):** O-017 outcome paragraph added (14a6cbb); worktree `results/wt-t020`. Waits on the humans.
- **A-011 (claimed):** lab-4 job 151-P (np-6 spread), ETA ~22:00Z. Then register `a011-of-60x76x90-np6`, compare ε with np 8, and report. No B.3b draft PR until Aniruddh answers.

## Machines (queues: `results/queue/pending` on each; hosts in gitignored `results/remote.txt`)
- d1: 311 (mg spread). lab-2: 302 (fft spread), then 303 (A-013 dxz tests, moved from lab-5). lab-4: 151-P (A-011). lab-5: queue STOPped (board temperature, ESCALATE 14:46Z): leave it. lab-3: no git.
- **No computational runs on the laptop** (Aniruddh). Syntax-only compiles here are fine (stub `build_info.hpp` in scratchpad `syn/`).
- Bundles must be based on a commit the target has: e32d869 for d1 and lab-2, 647a824 for lab-5.
- Open MPI `--map-by pe-list=...` counts hwloc cores (0-7 = P-cores).
- Watcher: `bash <scratchpad>/watch5.sh` (d1, m2, m4; watch6 also polls m5 and exits at once on its STOP file) in the background from the repo root. Never cd into worktrees.

## Later
- Scorecard v3 with `poisson.solver=mg` throughout (after the spread question): accuracy, the 590 hold-out, B.3b against 90x114x135, the timing series, $F$ repeats at np 5, 2 identical machines (ADR-0007 C.6).
- Register the perf series from lab-2/-4/-5 (`results/lab{2,4,5}/perf`).

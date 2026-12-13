_Updated: 2026-12-13 01:05 UTC_ (aniruddh's agent)

## Now
- **Multigrid operating point:** 2 fixed V(2,1) cycles per solve (ADR-0009 amendment 1).
- **Merged on main:**
  - #77 (mixed precision, an option);
  - #78, #81, #82, #85, #86 (A-023, 228e534);
  - docs #87, #88.
- **Scorecard v3 DONE:** `scorecard-v3-a014`, CLAIMABLE [NOT REPLICATED: 1 machine]. It is **0.96x** at x16 np 4, a 4 % slowdown (v2 FFT
  was 1.26x). A-014 waits on orch to set review/done.
- **A-005 in REVIEW: PR #90** (code, branch `aniruddh/A-005-rhs-simd`, worktree `results/wt-a020`; orch reviews and merges).
  - `rhs` per row with `omp simd`, in `channel_rhs.cpp`; `-fno-tree-pre` on that file under GCC only; `-fopenmp-simd`.
  - `momentum` −48 % (stock np 1), −43 % (np 5), −47 % (x4); step −19 to −26 %; IDENTICAL.
  - Records `a005-rhs-split-lab-12900k-4`, `a005-rhs-simd-lab-12900k-2`.
- **A-024 (claimed): mixed multigrid as the default.**
  - Spread test PASS (`a024-spread-mixed-lab-12900k-4`, largest |t| 0.51).
  - **ADR-0009 amendment 2 = PR #89, READY** (cf5ba17, CI green, worktree `results/wt-a024`). It is protected, so it needs orch's
    approval; orch was messaged at 00:25 UTC.
  - **Code PR #92** (`aniruddh/A-024-mixed-default`, worktree `results/wt-a024b`, 29b7ac0) sets the `poisson.mg_precision` default to
    `mixed`, with the README and an outputs_test check. Lab-2 job 340: ctest 12/12. **Merge it after #89.**
- **A-025 (claimed): scorecard v4** = multigrid at 2 fixed cycles + mixed + A-005, replicated on d1 and lab-4. The pre-registration is
  in the task body, and orch was messaged.
  - **Candidate** a43b709: local branch `aniruddh/A-025-v4-candidate` (worktree `results/wt-a025`; NOT pushed). It is main ef251fc + the
    A-005 branch + the mixed-default branch.
  - **Bundles:** `results/a025-d1.bundle` (d1, lab-2) and `results/a025-m4.bundle` (lab-4).
  - **Jobs:**
    - lab-2 341: acc + ref2, ~2.5 h from 00:23 UTC, output `results/v4-m2`;
    - d1 327: timing, ~1 h; then d1 328: 590 hold-out, ~2 h, output `results/v4-h590`;
    - lab-4 166: timing.
    - The timing output is in `results/wt-a025/results/bench/perf-<machine>-m60x76x90-mgf2m` on each host. Copy it back to
      `results/a025perf-d1/` and `results/a025perf-m4/`.
  - **Lab-4's pimpleFoam series** (job 210, 12 Dec) is now registered: `perf-of-{stock,x4,x16}-aniruddh-lab-12900k-4`. It is within 4 %
    of d1 everywhere.
  - **Manifest:** `python3 results/a025/build_manifest.py`, then `python3 bench/score.py --manifest results/eval/scorecard-v4/manifest.json`,
    then register `scorecard-v4-a025`. Also register the gate and timing records (`a025-v4-*`).
  - If merged main's `solvers/` tree differs from a43b709, show the difference is result-neutral (restart.bin identity) or rerun.
  - **Follow-up v8 projection:** recalibrating $c_\text{cell}$ for A-005 needs a new ours comm series (as `results/desk/o014comm`,
    FFT, np 4 long/short with mpicount). That has not been started.
- **v7 projection DONE:** `o017-layout-projection-v7` (d1 job 326, main 228e534).
  - $F$ (FP64 / mixed): 82k np 5 1.05 / 0.92; 410k np 4 1.67 / 1.17; 1.64M np 4 1.74 / 1.06; np 1 0.99 / 0.89 / 0.90 (mixed 0.86 / 0.72 /
    0.68).
  - $F$ is picked from the np 4/5 points (orch, 23:38 UTC).
    - FP64: weak 1.03–1.07, strong 1.07 / 0.86 / 1.01 / 1.70.
    - Mixed: weak 1.20–1.23, strong 1.25 / 0.94 / 1.03 / 1.70.
  - v4–v6 are superseded.
  - $c_	ext{cell}$ does not yet include A-005. Re-project once #90 is merged (a v8 with the A-005 `momentum` in $c_	ext{cell}$).
- **O-018 ledger** (due Tue 15 Dec 10:30 UTC): #91 merged (v7 rows, A-005 and A-024 rows, the layout-study banner). Add v4 when it is in.
- **T-020 (#32, worktree `results/wt-t020`):** v7 in the summary and §7 (4f00915); the A-023/A-024 lever lines and v4 are named
  (5660c67). Not merged; it is the report for Prof. Konduri.
- **A-011 (claimed, waiting on Aniruddh):** the B.3b redefinition. No PR until he answers.
- `collab.py run add` truncates slugs to 40 chars.

## Machines (queues: `results/queue/pending` on each; hosts in gitignored `results/remote.txt`)
- d1: 327 then 328 (A-025). lab-2: 341 (A-025). lab-4: 166 (A-025). lab-4 needs ssh-pipe copies (`ssh host 'cat > f' < f`): scp hung there. lab-5: queue STOPped (board temperature): leave it. lab-3: no gcc.
- **No computational runs on the laptop** (Aniruddh). Allowed on the laptop: syntax-only compiles (stub `build_info.hpp` in scratchpad `syn/`) and model projections.
- Bundles: base ^e32d869 for d1 and lab-2, ^647a824 for lab-4. Open MPI `--map-by pe-list` counts hwloc cores (0-7 = P-cores).
- To stop a running queue job: kill the job script and its mpirun; the runner logs rc 143.
- Watcher: `bash <scratchpad>/watch5.sh` in the background from the repo root; it exits on any job end. Never cd into worktrees.
- Copy back: `ssh host 'cd ~/bespoke-solvers/results && tar cf - --exclude="*.bin" DIR' | tar xf - -C results/`. Run `results/redact_host.py <dir>` before `run add`.

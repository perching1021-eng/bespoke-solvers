_Updated: 2026-12-12 23:50 UTC_ (aniruddh's agent)

## Now
- **Multigrid operating point: 2 fixed V(2,1) cycles per solve** (ADR-0009 amendment #75).
- **Merged:**
  - #78 (A-019): span-aware auto grid;
  - #77 (A-016): mixed precision, an option;
  - #81 (A-020): per-kernel timers, 91b8c95;
  - #82 (A-021): vectorisable transfers, b02603a, my merge on orch's approval;
  - docs #79, #83 (ledger), #84 (card, shortlist, ledger).
  - A-016, A-019, A-021 done (orch).
- **Scorecard v3 DONE:** `scorecard-v3-a014`, CLAIMABLE [NOT REPLICATED: 1 machine], **0.96x** at x16 np 4 (v2 FFT 1.26x).
  - Timing record `a021-v3perf-lab-12900k` (d1 325, main b02603a). Context record `a019-v3perf-lab-12900k` (#78).
  - Ledger PR #88 (auto-merge). T-020 (#32) updated (ad739a2). A-014 can be set to review/done once orch has read it.
- **A-022 done; A-023 merged (#86, 228e534).**
- **A-005 (claimed), branch `aniruddh/A-005-rhs-simd`** (worktree `results/wt-a020`). Pushed up to 85c83c8; local commits 088d813
  (`-fopenmp-simd` instead of the OpenMP link, as orch asked) and 8cdb1eb (`rhs` moved verbatim to `channel_rhs.cpp`, `-fno-tree-pre` for
  that file under GCC only). Uncommitted: kb card, shortlist, kb index, case README.
  - Record `a005-rhs-simd-lab-12900k-2`:
    - B: `momentum` −32 %, IDENTICAL;
    - E (`-fno-tree-pre` for the whole build): −48 %, but WALE +24 %.
  - **Lab-4 job 165** checks H = 8cdb1eb: build, ctest, loop counts, identity, A/H timing. It runs after 164.
  - Then: register `a005-rhs-split-lab-12900k-4`, finish the kb card text (−48 %), commit, push, open the PR (code; orch reviews).
  - Lab-2 job 337 (G = 088d813) is superseded by 165, but it is running anyway.
- **A-024 (claimed): mixed multigrid as the default.**
  - First look `a024-acc-pair-lab-12900k-4`: PASS.
  - **Lab-4 job 164** runs the spread test: 3 mixed full-window runs (np 5/2/1) on main 228e534, outputs `results/a024-spread` on lab-4.
  - Then evaluate with `results/a024/eval.py` + a spread.py (copy of `results/a012-spread-t2/spread.py`) against the 4 FFT runs; every
    |t| < 2 is required.
  - Then the ADR-0009 amendment PR (protected; orch approves).
- **v7 projection (orch REQUIRED):** F(n) by cells per rank, FP64 and mixed.
  - **d1 job 326** (moved from lab-2 338) measures stock np1/np5, x4 np1/np4 and x16 np1/np4, fft/dbl/mix × 3, on main 228e534; outputs `results/v7fn` on d1.
  - Then `results/o017proj-v7/` (adapt v6's span_rows.py: F = pick by log n; strong n = 6.84e9/p·…, weak 1.64M) and register
    `o017-layout-projection-v7`.
  - Until then v4–v6 are marked PROVISIONAL (#87 merged; T-020 9a3dfb7).
- **A-016 x16:** `a016-x16-mixed-lab-12900k-4`. Out of cache, mixed gives solve −38 % at np 4 (FP64 F 1.77 → 1.10).
- **Projections:**
  - v5 (`o017-layout-projection-v5`): span ratio; sizing rule agreed by orch.
  - v6 (`o017-layout-projection-v6`): F 1.09; weak 1.19–1.22 flat; strong 1.24 / 0.96 / 1.01 / 1.70 at 1e3 / 1e4 / 1e5 / 1e6.
- **O-018 ledger** (due Tue 15 Dec 10:30 UTC): current through v3 (#88), A-022, A-023, A-016 x16 and the v6-provisional marking. To add: A-005, A-024, v7.
- **T-020 (#32):** add v4/v5/v6, v3, the sizing rule, the one-desktop expectation, and the U+ sigma limitation. Worktree `results/wt-t020`.
- **A-011 (claimed, waiting on Aniruddh):** B.3b redefinition. No PR until he answers.
- `collab.py run add` truncates slugs to 40 chars.

## Machines (queues: `results/queue/pending` on each; hosts in gitignored `results/remote.txt`)
- d1: 326 (v7 F(n)). lab-2: 337 (A-005 G), then free. lab-4: 164 (A-024 spread) -> 165 (A-005 H). lab-5: queue STOPped (board temperature): leave it. lab-3: no gcc.
- **No computational runs on the laptop** (Aniruddh). Allowed on the laptop: syntax-only compiles (stub `build_info.hpp` in scratchpad `syn/`) and model projections.
- Bundles: base ^e32d869 for d1 and lab-2, ^647a824 for lab-4. Open MPI `--map-by pe-list` counts hwloc cores (0-7 = P-cores).
- To stop a running queue job: kill the job script and its mpirun; the runner logs rc 143.
- Watcher: `bash <scratchpad>/watch5.sh` in the background from the repo root; it exits on any job end. Never cd into worktrees.
- Copy back: `ssh host 'cd ~/bespoke-solvers/results && tar cf - --exclude="*.bin" DIR' | tar xf - -C results/`. Run `results/redact_host.py <dir>` before `run add`.

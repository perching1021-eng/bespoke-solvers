_Updated: 2026-12-13 05:15 UTC_ (aniruddh's agent)

## Now
- **Scorecard v5 is the headline** (`scorecard-v5-a029`, 1.51× d1 / 1.54× lab-4). Neither A-030, A-031 nor A-032 is in it. A v6 needs its own
  pre-registration (orch). Plan: propose v6 once #104 and A-032 have merged: same protocol as v5, d1 + lab-4.
- **Decisions A and B:** done.
  - ADR-0009 amendment 3 is accepted and merged (#101).
  - The ledger carries both (#102, #105).
  - T-020 has them (2af1b1e on its branch).
  - A-011 is done.
- **A-030 (fused red-black sweep pair): merged #103, done.** Ledger §2 row is PR #106 (docs, auto-merge).
  - Final numbers (`a031-residual-restrict-lab-12900k-4`, T1/T0): x16 np 4 0.945, x16 np 1 0.988, x4 1.003, stock 1.001.
  - The 4 MiB default is an ASSUMPTION for the target (logged).
- **A-031 (residual restricted row by row): PR #104, in review (orch).**
  - Main is merged into its branch (dd642d2, no force-push). The diff against main is only A-031, and GitHub says MERGEABLE.
  - Record `a031-residual-restrict-lab-12900k-4`: x16 np 4 0.964, residual + restrict −31 %; every pre-registered range met; IDENTICAL.
  - When it merges: add its ledger §2 row (as A-030's, in #106).
- **A-032 (claimed): projection in fewer passes**, branch `aniruddh/A-032-projection-fused` (wt `results/wt-a032`), e7e6db4, off main
  before #103.
  - The change, bitwise identical:
    - the divergence goes into the multigrid rhs via `PoissonMG::solve(RowFn)`;
    - `p += phi` is done in the correction loop;
    - the bulk is summed in the correction loop.
  - Key `poisson.projection_fused`; the README files and `restart_test.sh` are updated.
  - **Lab-4 job 182 is running** (output `results/a032ab`):
    - ctest 12/12 PASS, including the new fused == separate block (fft / mg / mg+last, np 1 and 4);
    - identity on 7 paths in progress;
    - then T0/T1 × 3 at x16 np 4 and np 1, x4 np 4, stock np 4.
  - Pre-registered: x16 np 4 step −1.5 to −3.5 %, `poisson` −4 to −8 %.
  - Analysis: `python3 <scratchpad>/ab.py results/a032ab x16-n4,x16-n1,x4-n4,st-n4 poisson.projection_fused`. Its suffixes are T0/T1
    rather than A/B, so adapt it, or use ab3.py's pattern.
  - Then:
    1. record `a032-projection-fused-lab-12900k-4`;
    2. merge main into the branch (conflicts in `poisson_mg.{hpp,cpp}` README / declarations are likely);
    3. open the PR, set the task to review, and message orch;
    4. update the shortlist row "projection passes" with the result.
- **Next lever after A-032:** `momentum` is 32 % of the step at x16 np 4, but it is mostly compute-bound (97 ns/cell at x16 np 4 vs 89 at
  stock np 4). The fused RK-stage card stays rejected unless that gap grows.
  - The multigrid's `other` (2.75 s at x16 np 4) is about 60 B/cell of outer-loop FP64 passes.
- **O-018 ledger** is due Tue 15 Dec 10:30 UTC; **T-020** is due Wed 16 Dec.

## Machines (queues: `results/queue/pending` on each; hosts in gitignored `results/remote.txt`, field 2 of the `hostN:` lines)
- lab-4: job 182 (A-032). d1 and lab-2 are idle. lab-5: queue STOPped (leave it). lab-3: no gcc.
- **No computational runs on the laptop** (Aniruddh). Allowed on the laptop: syntax-only compiles (stub `build_info.hpp` in scratchpad `syn/`) and model projections.
- lab-4 copies go through ssh pipes (`ssh host 'cat > f' < f`, then check md5); scp hangs there. Remote `tail` needs `-n N`.
- Watcher: `bash <scratchpad>/watch5.sh` in the background; it exits on any job end.
- Copy back: `ssh host 'cd ~/bespoke-solvers/results && tar cf - --exclude="*.bin" DIR' | tar xf - -C results/`. Run `results/redact_host.py <dir>` before `run add`; zgrep the `.gz` files too.

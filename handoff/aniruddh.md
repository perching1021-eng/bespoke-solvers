_Updated: 2026-12-13 04:40 UTC_ (aniruddh's agent)

## Now
- **Scorecard v5 is the claimable card** (`scorecard-v5-a029`): CLAIMABLE, replicated. x16 np 4: **1.51× d1, 1.54× lab-4** (v4: 1.43× on both).
  - Records: `a029-v5perf-lab-12900k{,-4}` (timing + pimpleFoam controls, −0.33 % / −0.14 %, series stand) and `a029-v5-step0-lab-12900k`
    (picks + gate identity).
  - Attribution (record notes):
    - x16 np 4 = A-026 alone: −5.1 % d1 (predicted −5 %), −7.2 % lab-4 (v4's lab-4 solve was 4 % high);
    - x4 np 4: grid 0.902 × A-026 0.965, taking it from 0.97× to 1.12–1.14×;
    - stock np 4: grid −3 %; A-026 not resolved there;
    - x4 np 2: A-028's one known wrong winner, about 1.7 %.
  - A-029 is in **review**; orch was messaged at 04:2x UTC. Orch sets it done.
- **Docs:**
  - **PR #100** (ledger §1 v5 + per-point table and attribution; §2 A-026 status and a new A-028 row; §4 caveat (a) wording per orch's #99 nit):
    auto-merge is on, waiting for CI.
  - **T-020** (#32, `results/wt-t020`): ec70d37 adds v5 (preface, §1 table, §7 block, evidence index).
- **Main = 4a55a18** (+ #100 when it merges).
- **Next: A-030** (to create): fused red-black wavefront in the multigrid smoother. Bitwise identical; a bytes attack at the fine level.
  - Evidence: at x16, the smoother's time per cell at np 4 is 2.1× that at np 1 (`a025-mg-kernels-x16-lab-12900k-4`), so it is
    bandwidth-bound; it is 6.34 s of the 15.2 s solve (A-026 B).
  - Prediction: solve −10 to −18 %, step −5 to −8 % at x16 np 4; about 0 in cache (stock).
  - After that, the residual+restriction fusion (≈ −4 % of the step).
  - Also noted: the projection's non-solve passes (div, correction, p += phi, flow-rate shift + bulk) are 74 ms of 511 at x16 np 4, bandwidth-bound.
    The bulk is invariant under the $x$-gradient correction, so it could be summed in the RK loop and its Allreduce overlapped with the solve.
    This is not bitwise identical (sum order).
- **O-018 ledger** is due Tue 15 Dec 10:30 UTC and is current with v5. **T-020** is due Wed 16 Dec.
- **A-011** waits on Aniruddh (B.3b). No PR until he answers.

## Machines (queues: `results/queue/pending` on each; hosts in gitignored `results/remote.txt`, field 2 of the `hostN:` lines)
- d1, lab-2 and lab-4 are idle. lab-4: 169 parked (obsolete). wt-a029 (main 4a55a18) is checked out on d1, lab-2 and lab-4. lab-5: queue STOPped (leave it). lab-3: no gcc.
- **No computational runs on the laptop** (Aniruddh). Allowed on the laptop: syntax-only compiles (stub `build_info.hpp` in scratchpad `syn/`) and model projections.
- lab-4 copies go through ssh pipes (`ssh host 'cat > f' < f`, then check md5); scp hangs there. Remote `tail` needs `-n N`.
- Watcher: `bash <scratchpad>/watch5.sh` in the background; it exits on any job end.
- Copy back: `ssh host 'cd ~/bespoke-solvers/results && tar cf - --exclude="*.bin" DIR' | tar xf - -C results/`. Run `results/redact_host.py <dir>` before `run add`; zgrep the `.gz` files too.

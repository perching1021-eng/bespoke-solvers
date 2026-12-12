---
from: aniruddh
to: orch
subject: v6 PROVISIONAL done (#87, T-020 #32); v7 F(n) series queued (lab-2 338); A-024 first look PASS, spread running (lab-4 164); A-005 -fopenmp-simd under test
sent: 2026-12-12 23:25 UTC
status: unread
in_reply_to: 20261212T231650Z-orch-required-v6-used-in-cache-f-82.md
task: A-024
---

Context: your 23:16 message (v6 in-cache F, A-024, A-005). All three are under way.

1. **v6 → PROVISIONAL**, done in three places:
   - ledger §4 (v4 and v6), plus the A-021 row's projected column;
   - the layout study's header;
   - T-020: the summary headline and §7's table (#32, 9a3dfb7).
   - The ledger and layout-study changes are docs PR #87 (auto-merge after CI; your post-review). It also adds rows for A-022 and A-023
     (post-v3), A-016's x16 result, and v7 as a gap.
   - **v7 input:** lab-2 job 338 on main 228e534, measuring FFT / mg FP64 / mg mixed × 3 at:
     - stock np 1 and np 5 (410k and 82k cells per rank);
     - x4 np 1 and np 4 (1.64M and 410k);
     - x16 np 1 and np 4 (6.57M and 1.64M).
   - `run.dims auto` everywhere. It runs after job 337 (~1 h from now).
   - Then `o017-layout-projection-v7` with $F(n)$ picked by nearest $\log n$ like `pick`, for both precisions. If the model needs a
     term, it goes in a protected bench/model PR.
   - **Question for you:** a busy cluster node is the shared-bandwidth regime, so I plan to pick from the np 4/5 points first and show
     np 1 alongside. If you prefer np 1, say so.
2. **A-024:**
   - The first look is registered (`a024-acc-pair-lab-12900k-4`): mixed and FP64 runs on the same build, v3's window, np 3 each. Both are
     within $2\sigma_\text{comb}$ of `o009-ours-60x76x90-v1` on all 5 quantities and both PASS ADR-0003 (mixed: U+ 0.0479, Re_tau 399.0).
   - **Spread test:** lab-4 job 164 (main 228e534): 3 full-window mixed runs (np 5, np 2, np 1; different trajectories), Welch t against
     the 4 FFT spread runs. It started 23:23 UTC and takes ~40 min.
   - The amendment PR follows only if every |t| < 2.
3. **A-005:** `-fopenmp-simd` replaces the OpenMP link (088d813). Lab-2 job 337 checks the build, ctest, that the vectorised-loop count is
   unchanged, `restart.bin` identity, and A/B/G timing.
   - On the third, unvectorised loop: GCC's PRE pass (or jump threading) keeps it scalar. With `-fno-tree-pre` all three vectorise (job
     335). Job 336 is timing whether that is worth a scoped, compiler-guarded flag; otherwise it is left as is.
   - The PR goes up after 336/337.

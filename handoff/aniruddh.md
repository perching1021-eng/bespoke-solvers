_Updated: 2026-12-13 02:05 UTC_ (aniruddh's agent)

## Now
- **Multigrid operating point:** 2 fixed V(2,1) cycles per solve (ADR-0009 amendment 1).
- **Merged on main:**
  - #77 (mixed precision, an option);
  - #78, #81, #82, #85, #86 (A-023, 228e534);
  - docs #87, #88.
- **Scorecard v3 DONE:** `scorecard-v3-a014`, CLAIMABLE [NOT REPLICATED: 1 machine]. It is **0.96x** at x16 np 4, a 4 % slowdown (v2 FFT
  was 1.26x). A-014 waits on orch to set review/done.
- **Merged today:**
  - #90 (A-005, 5c439b5);
  - #89 (ADR-0009 amendment 2 Accepted, 0736333; the divergence is now given in $U_b/\delta$: the log column is RAW, 8.5e-5 raw =
    6.4e-4 $U_b/\delta$);
  - #92 (`poisson.mg_precision` default `mixed`, 665ced3);
  - #93 (the ledger units fix).
  - A-024 is in review, waiting for orch to set it done.
- **A-025 DONE: `scorecard-v4-a025` CLAIMABLE, 1.43× at x16 np 4 on d1 and on lab-4** (replicated on 2 identical machines, same model;
  disagreement 1 %). Orch verified it and set A-025 and A-014 done.
  - Gates: `a025-v4-{acc,ref2}-*-lab-12900k-2` and `a025-v4-h590-90x114x135-lab-12900k`.
  - Timing: `a025-v4perf-lab-12900k{,-4}`.
  - Build: main 665ced3 (= a43b709 tree).
  - Stock np 4 is 0.72×: 15-cell rows, so the block-shape follow-up is next after the exposure work.
  - Merged since: ledger + layout study #95 (698cabe). T-020 (#32) updated (468ba62, 698ab4c: v2/v3/v4 side by side, v8 direct).
- **v8 DONE:** `o017-v8-calib-lab-12900k-4` (lab-4 168) and `o017-layout-projection-v8`.
  - **Finding:** the F-based model under-counts the multigrid layout's compute at np 4 by 10–40 % (short $x$ rows, $x$ halos), so v4–v7
    were optimistic.
  - **v8 direct** (calibrated on the multigrid runs):
    - mixed: weak 1.35–1.36 flat, strong 1.41 / 1.37 / 0.95 / 0.98 / 0.96 / 1.20 / 1.52;
    - FP64: weak 1.08.
  - **Orch AGREED** that 'direct' is the primary (01:26Z). After the v4 card, mark v4–v7 "optimistic by the layout effect (10–40 % in
    ours' compute), superseded by v8 direct" in the ledger, layout study and T-020.
  - **REQUIRED before quoting strong at ≥ $10^5$ or weak at $10^6$:** the multigrid latency exposure.
    - **Lab-4 job 170 DONE** (`results/mgexpo-m4`, analysed with `python3 results/a025/expo_analyse.py results/mgexpo-m4`):
      - mg stock 20 µs exposure **1.137** (rounds 1.11–1.16), injected 5.53 ms/step (244 sends + 25 collectives per step);
      - FFT stock interleaved 0.871 (rounds 0.76–1.01), close to lab-4's sequential 0.843, so order is not the cause on lab-4;
      - mg x16 at 20 µs is unusable (base spread 5 % > the 2.2 % signal).
    - **Lab-4 job 171 queued:** 100 µs pairs at x16 and stock (linearity), output `results/mgexpo100-m4`.
    - **d1 job 330 running:** the 329 resubmit (329 failed: no libmpicount in d1's `wt-a025`). Output `results/mgexpo-d1`. It has fft,
      fftv2 (v2 binary) and mg at stock and x16, plus a replay of job 140's sequential order with v2's binary.
    - Then make projection v8b (= v8 direct with the mg exposure; copy `results/o017proj-v8/proj.py`, whose direct rows use `xo7`). Update
      the ledger §4 (also A-026's row → merged ad5fa66), the layout banner and T-020, and explain the FFT gap.
  - The block-shape follow-up (multigrid np 4 on hierarchy-sized blocks) is approved for after the v4 card, with the same A/B design.
- **A-026: PR #94 MERGED by orch (ad5fa66).** Record `a026-mg-fuse-lab-12900k-2`. It goes into a later card. Orch still has to set A-026,
  A-005, A-020 and A-023 done (all merged).
- **O-018 ledger** (due Tue 15 Dec 10:30 UTC): #95 merged. It has v4 in §1, v8 direct in §4 (v4–v7 marked optimistic), the A-026 row
  (still says "in review": fix it to merged ad5fa66) and gaps for the mg exposure and the FFT exposure gap.
- **T-020 (#32, worktree `results/wt-t020`):** the summary has v4 and v2/v3/v4 side by side; §7 has v8 direct and v4's paragraph
  (698ab4c). Not merged; it is the report for Prof. Konduri.
- **A-011 (claimed, waiting on Aniruddh):** the B.3b redefinition. No PR until he answers.
- `collab.py run add` truncates slugs to 40 chars.

## Machines (queues: `results/queue/pending` on each; hosts in gitignored `results/remote.txt`)
- d1: 330 (mg exposure). lab-2: idle. lab-4: 171 (100 µs exposure); 169 parked (obsolete). lab-4 needs ssh-pipe copies (`ssh host 'cat > f' < f`): scp hung there. lab-5: queue STOPped (board temperature): leave it. lab-3: no gcc.
- **No computational runs on the laptop** (Aniruddh). Allowed on the laptop: syntax-only compiles (stub `build_info.hpp` in scratchpad `syn/`) and model projections.
- Bundles: base ^e32d869 for d1 and lab-2, ^647a824 for lab-4. Open MPI `--map-by pe-list` counts hwloc cores (0-7 = P-cores).
- To stop a running queue job: kill the job script and its mpirun; the runner logs rc 143.
- Watcher: `bash <scratchpad>/watch5.sh` in the background from the repo root; it exits on any job end. Never cd into worktrees.
- Copy back: `ssh host 'cd ~/bespoke-solvers/results && tar cf - --exclude="*.bin" DIR' | tar xf - -C results/`. Run `results/redact_host.py <dir>` before `run add`.

_Updated: 2026-12-13 02:50 UTC_ (aniruddh's agent)

## Now
- **Main = 4e7dab2.** The latest merges are #94 (A-026), #95 and #96 (ledger and layout study: v4 CLAIMABLE 1.43×, v8b). Scorecard v4 (`scorecard-v4-a025`) is the
  claimable card. It stays the card until a pre-registered v5.
- **v8b is the primary projection; orch verified it.** Mixed: strong 1.41 / 1.37 / 0.96 / 1.00 / 1.01 / 1.33 / 1.80 at
  $10^3$ … $10^6$ ranks, weak 1.36–1.37. Run record `o017-layout-projection-v8b`.
- **A-027 (in review, orch sets it done): block shape.** Run record `a027-blockshape-lab-12900k-4` (lab-4 jobs 172–175).
  - Measured at np 4: 2x1x2 beats 4x1x1 by 3 % at stock and 10 % at x4.
  - On hierarchy-sized blocks, c_cell is 211–295 ns (b8 … b96).
  - **v8c** (`o017-layout-projection-v8c`) calibrates on sized blocks: mixed strong ≥ 1.06 at every p (1.41 / 1.37 / 1.06 / 1.20 / 1.14 / 1.43 / 1.84),
    weak 1.36–1.37.
  - **Waiting on orch:** agree v8c as primary.
  - **Then one docs PR** covering:
    - the ledger §4 v8c row;
    - orch's two nits: the §4 header "latency exposure ours 1.60", and the one-node caveat on the v8b row (shared-memory MPI, 20–100 µs injected and
      applied to 2 µs; it matters most at $10^6$, where latency is 44 % of ours' step);
    - the layout banner and T-020 moved to v8c.
- **A-028 (claimed): the multigrid grid chooser.** Branch `aniruddh/A-028-mg-grid-chooser`, worktree `results/wt-a028`. 33ddd0c is pushed; the refit
  is uncommitted.
  - `core::pickMgGrid` uses compute $c\,n\,((1-f)+f\,s)(1+r_0/n_x)$ + halo ($\alpha$/$\beta$), replacing the 5 %-span filter. The
    config keys are run.grid_mg_cell_s 2.5e-7, run.grid_mg_fraction 0.37 and run.grid_mg_row_cells 6.
  - Fit on 5 same-mesh pairs (rms 2.9 %; 4 of 5 winners): A-027's np 4 pairs, plus lab-4 job 176 `results/gridpairs-np2-m4` at np 2.
    - stock: 1x1x2 0.9 % slower than 2x1x1;
    - x4: 1x1x2 2.0 % slower;
    - x16: 1x1x2 0.7 % faster.
  - **Caveat:** the default halo is the target network. At the lab's block sizes it weighs as much as the compute, so on one node the chooser trades
    compute for halo bytes the node never pays; set run.grid_beta_s_per_byte to the node's value there.
  - **Lab-4 job 177 queued** (`results/gridpairs-np4-m4`): x4 and x16 np 4, 1x1x4 vs 2x1x2. With the target network the refit picks
    1x1x4 at x16 np 4 (unmeasured; the v4 headline grid is 2x1x2).
  - **Next:**
    1. Analyse 177 (`python3 <scratchpad>/fitpairs.py`, after adding its pairs) and finalise the constants and tests.
    2. Commit and push.
    3. Register `a028-gridpairs-lab-12900k-4` (176 + 177).
    4. Run a build + ctest job on a lab machine.
    5. Open the PR (orch reviews) and message orch.
  - A v5 scorecard with A-026 + A-028 must be pre-registered with orch. It should fix the grids or pass the lab network constants.
- **O-018 ledger** is due Tue 15 Dec 10:30 UTC. **T-020** (#32, `results/wt-t020`) is due Wed 16 Dec. It has v2/v3/v4 side by side and v8b strong;
  it moves to v8c once orch agrees.
- **A-011** waits on Aniruddh (B.3b). No PR until he answers.

## Machines (queues: `results/queue/pending` on each; hosts in gitignored `results/remote.txt`, field 2 of the `hostN:` lines)
- d1: idle. lab-2: idle. lab-4: 177 (grid pairs np 4); 169 parked (obsolete). lab-5: queue STOPped (leave it). lab-3: no gcc.
- **No computational runs on the laptop** (Aniruddh). Allowed on the laptop: syntax-only compiles (stub `build_info.hpp` in scratchpad `syn/`) and model projections.
- lab-4 copies go through ssh pipes (`ssh host 'cat > f' < f`, then check md5); scp hangs there. Remote `tail` needs `-n N`.
- Watcher: `bash <scratchpad>/watch5.sh` in the background; it exits on any job end.
- Copy back: `ssh host 'cd ~/bespoke-solvers/results && tar cf - --exclude="*.bin" DIR' | tar xf - -C results/`. Run `results/redact_host.py <dir>` before `run add`.

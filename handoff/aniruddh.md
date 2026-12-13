_Updated: 2026-12-13 03:00 UTC_ (aniruddh's agent)

## Now
- Scorecard v4 (`scorecard-v4-a025`, CLAIMABLE 1.43×, replicated) is the claimable card. It stays the card until a pre-registered v5.
- **Main = a2e0ce2** (#97: the ledger and layout study have **v8c as primary**, labelled "sized blocks, assumes the grid chooser picks them (A-028)").
  - v8c, mixed: strong 1.41 / 1.37 / 1.06 / 1.20 / 1.14 / 1.43 / 1.84; weak 1.36–1.37.
  - Caveat (a), pimpleFoam's 3 size points; caveat (b), one desktop at np 4, FP64 not re-measured.
  - The #96 nits are fixed. A-027 is done (orch).
- **A-028 PR #98 is in review** (orch reviews and merges). Branch `aniruddh/A-028-mg-grid-chooser`, 12c9ec5, `results/wt-a028`.
  - **Model:** compute $c\,n\,((1-f)+f\,s)(1+r_0/n_x)$ + α/β halo. Keys: run.grid_mg_cell_s 2.5e-7, run.grid_mg_fraction 0.49, run.grid_mg_row_cells 8.
  - **Fit:** 7 same-mesh pairs, 2.6 % rms (`a028-gridpairs-lab-12900k-4`).
  - **Checks** (`a028-checks-lab-12900k-2`): ctest 12/12; fixed-grid restarts bitwise identical to main; auto at stock np 4 is identical to explicit 2x1x2; the
    target-mesh table test is in.
  - **Default halo = target network:** x16 np 4 picks 1x1x4 there, measured 3.5 % slower on one node. A v5 scorecard must fix the grids or pass the node beta
    (offered to orch).
  - **When #98 merges:** take the A-028 label off v8c in the ledger §4 row, the gaps line, the layout banner and T-020 (docs PR).
- **Caveat (a) check, d1 job 332** (resubmit of 331, which lacked `--parser openfoam`): pimpleFoam calibration points with mpicount, output
  `results/ofcal2-d1`:
  - b23: SIZE 2x3 at np 4, 90k/rank (the $10^4$ point);
  - s6: stock at np 6, 10k/rank (the $10^5$ point);
  - x4c: x4 at np 4, the control against o014comm's 2634.7 ns.
  - Analysis: `python3 results/o017proj-v8c-of/proj.py`, which writes proj.md/json with v8c's rows for pimpleFoam's 3 and 5 points.
  - Then register `o017-v8c-of-calibration-lab-12900k` (data + projection) and add a ledger and T-020 line.
- **O-018 ledger** is due Tue 15 Dec 10:30 UTC. **T-020** (#32, `results/wt-t020`) is due Wed 16 Dec. It has v2/v3/v4 side by side and v8c (b8ac045),
  with the A-028 label and caveats.
- **A-011** waits on Aniruddh (B.3b). No PR until he answers.

## Machines (queues: `results/queue/pending` on each; hosts in gitignored `results/remote.txt`, field 2 of the `hostN:` lines)
- d1: 332 (pimpleFoam calibration points). lab-2: idle. lab-4: idle; 169 parked (obsolete). lab-5: queue STOPped (leave it). lab-3: no gcc.
- **No computational runs on the laptop** (Aniruddh). Allowed on the laptop: syntax-only compiles (stub `build_info.hpp` in scratchpad `syn/`) and model projections.
- lab-4 copies go through ssh pipes (`ssh host 'cat > f' < f`, then check md5); scp hangs there. Remote `tail` needs `-n N`.
- Watcher: `bash <scratchpad>/watch5.sh` in the background; it exits on any job end.
- Copy back: `ssh host 'cd ~/bespoke-solvers/results && tar cf - --exclude="*.bin" DIR' | tar xf - -C results/`. Run `results/redact_host.py <dir>` before `run add`.

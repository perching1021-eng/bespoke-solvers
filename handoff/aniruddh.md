_Updated: 2026-12-13 01:10 UTC_ (aniruddh's agent)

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
- **A-025 (claimed): scorecard v4** = multigrid at 2 fixed cycles + mixed + A-005. Orch accepted the pre-registration.
  - **Provenance:** main 665ced3's `solvers/` tree is b252320, the same as candidate a43b709's (pushed as `aniruddh/A-025-v4-candidate`).
    Cite main 665ced3.
  - **Timing records:** `a025-v4perf-lab-12900k` (d1; x16 np 4 587.3 ms/step against v3's 866.4) and `a025-v4perf-lab-12900k-4` (lab-4,
    within 5.3 %). Lab-4's pimpleFoam: `perf-of-*-aniruddh-lab-12900k-4`, notes completed as orch asked.
  - **Gates running:**
    - lab-2 341 (acc + ref2, output `results/v4-m2` there, from 00:23 UTC, ~2.5 h);
    - d1 328 (590 hold-out, output `results/v4-h590`, from 00:51 UTC, ~2 h).
  - **Then:**
    - copy `acc`, `ref2` and `s2` back (exclude `*.bin`);
    - `python3 results/a025/build_manifest.py`;
    - `python3 bench/score.py --manifest results/eval/scorecard-v4/manifest.json` (and `--json`);
    - register the gate records `a025-v4-acc-*`, `a025-v4-ref2-*`, `a025-v4-h590-*` and the card `scorecard-v4-a025`;
    - the wording is **"replicated on 2 identical machines (same model)"**;
    - then the ledger, T-020, and a message to orch.
- **v8 (orch asked):** lab-4 job 168 repeats d1 job 140's ours comm recipe on the A-005 binary (FFT at run.dims mpi + multigrid mixed
  and double; output `results/v8comm` on lab-4). Then recalibrate: v7's `proj.py` with a new `calf`/`cal` from these records, and the
  solve share $\phi$ from the FFT timers.
- **Lab-4 job 167:** per-kernel multigrid split at x16 np 4/1, mixed and double (output `results/a025mgk`). It is for picking the next
  lever.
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
- d1: 328 (A-025 hold-out). lab-2: 341 (A-025 gates). lab-4: 167 (mg kernels) then 168 (v8 calibration). lab-4 needs ssh-pipe copies (`ssh host 'cat > f' < f`): scp hung there. lab-5: queue STOPped (board temperature): leave it. lab-3: no gcc.
- **No computational runs on the laptop** (Aniruddh). Allowed on the laptop: syntax-only compiles (stub `build_info.hpp` in scratchpad `syn/`) and model projections.
- Bundles: base ^e32d869 for d1 and lab-2, ^647a824 for lab-4. Open MPI `--map-by pe-list` counts hwloc cores (0-7 = P-cores).
- To stop a running queue job: kill the job script and its mpirun; the runner logs rc 143.
- Watcher: `bash <scratchpad>/watch5.sh` in the background from the repo root; it exits on any job end. Never cd into worktrees.
- Copy back: `ssh host 'cd ~/bespoke-solvers/results && tar cf - --exclude="*.bin" DIR' | tar xf - -C results/`. Run `results/redact_host.py <dir>` before `run add`.

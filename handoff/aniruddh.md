_Updated: 2026-12-13 03:12 UTC_ (aniruddh's agent)

## Now
- Scorecard v4 (`scorecard-v4-a025`, CLAIMABLE 1.43×, replicated) is the claimable card. It stays the card until a pre-registered v5.
- **Main = 4a55a18.**
  - **#98 (A-028) merged** (b428d5a). Orch set A-028 done.
  - **#97 and #99 merged.** v8c is primary, quoted as "v8c (sized blocks; the auto grid picks them, A-028 test)". Caveats (a) and (b) stay.
  - **Caveat (a) was checked at $10^4$** (`o017-v8c-ofcal-lab-12900k`): with a like-for-like pimpleFoam point (90k/rank, np 4) the ratio is 1.17, against the
    published 1.06. The s6 point (np 6) was not adopted.
- **A-029 (claimed): scorecard v5.** The pre-registration is in the task body. It uses `run.dims auto` with the node's α 5e-7 and β 4.7e-10 as machine config,
  and the picks are listed.
  - **Step 0 PASSED** (`a029-v5-step0-lab-12900k`):
    - picks as pre-registered on d1 and lab-4;
    - gate identity v4 vs v5 IDENTICAL (acc, ref2 on lab-2; h590 on d1), so v4's gate records carry over.
  - **Waiting on orch's OK** for timing. Jobs are written, not queued: `results/a025/jobs/334-X-a029-perf-d1.sh` (d1) and `179-X-a029-perf-m4.sh`
    (lab-4). Copy each to its machine's `results/a025/jobs/` and `queue/pending/`.
  - **After timing:** build the manifest with v4's `build_manifest.py` (in `results/a025/`; copy its v4 use).
    - Timing: the new `perf-*-mgf2m5` records.
    - Gates: v4's acc, ref2 and h590 records; dt.ours from v4's acc.
    - Then run `score.py`, register `scorecard-v5-a029`, and update the ledger §1 and T-020 with v4 beside v5.
- **O-018 ledger** is due Tue 15 Dec 10:30 UTC. **T-020** (#32, `results/wt-t020`) is due Wed 16 Dec. It has v2/v3/v4 side by side and v8c (b8ac045),
  with the A-028 label and caveats.
- **A-011** waits on Aniruddh (B.3b). No PR until he answers.

## Machines (queues: `results/queue/pending` on each; hosts in gitignored `results/remote.txt`, field 2 of the `hostN:` lines)
- d1, lab-2, lab-4: idle (v5 timing ready, waiting on orch). lab-4: 169 parked (obsolete). wt-a029 (main 4a55a18) is checked out on d1, lab-2 and lab-4. lab-5: queue STOPped (leave it). lab-3: no gcc.
- **No computational runs on the laptop** (Aniruddh). Allowed on the laptop: syntax-only compiles (stub `build_info.hpp` in scratchpad `syn/`) and model projections.
- lab-4 copies go through ssh pipes (`ssh host 'cat > f' < f`, then check md5); scp hangs there. Remote `tail` needs `-n N`.
- Watcher: `bash <scratchpad>/watch5.sh` in the background; it exits on any job end.
- Copy back: `ssh host 'cd ~/bespoke-solvers/results && tar cf - --exclude="*.bin" DIR' | tar xf - -C results/`. Run `results/redact_host.py <dir>` before `run add`.

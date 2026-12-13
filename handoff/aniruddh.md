_Updated: 2026-12-13 03:30 UTC_ (aniruddh's agent)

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
  - **Orch APPROVED** (03:18Z) with one addition: a pimpleFoam control, x16 np 4 with v4's recipe, 3 repeats before and 3 after ours' series.
    - Rule: the median of the 6 must be within ±3 % of the series value used (d1 0.96316, lab-4 0.95684 s/step); otherwise that machine's
      pimpleFoam series is re-timed in the same session. The jobs do this automatically and write `ofctl-verdict.txt`.
  - **Timing queued:** d1 job 334 and lab-4 job 179. Outputs:
    - `results/a029perf-{d1,m4}` (control, perf.txt);
    - ours' records in `results/wt-a029/results/bench/perf-<M>-m60x76x90-mgf2m5` on each machine.
  - **After timing:** build the manifest with v4's `build_manifest.py` (in `results/a025/`; copy its v4 use).
    - Timing: the new `perf-*-mgf2m5` records.
    - Gates: v4's acc, ref2 and h590 records; dt.ours from v4's acc.
    - Then run `score.py`, register `scorecard-v5-a029`, and update the ledger §1 and T-020 with v4 beside v5.
    - Orch's reporting asks: the x16 np 4 change vs v4 is A-026 alone (predicted step −5 %); for stock and x4 np 4, give the grid change
      and A-026 separately (per-kernel timers from a027/a028).
    - Fix in that docs PR (orch's #99 nit): the ledger's caveat (a) should read 'not re-examined except at $10^4$ (checked: 1.17)'.
- **O-018 ledger** is due Tue 15 Dec 10:30 UTC. **T-020** (#32, `results/wt-t020`) is due Wed 16 Dec. It has v2/v3/v4 side by side and v8c (b8ac045),
  with the A-028 label and caveats.
- **A-011** waits on Aniruddh (B.3b). No PR until he answers.

## Machines (queues: `results/queue/pending` on each; hosts in gitignored `results/remote.txt`, field 2 of the `hostN:` lines)
- d1: 334 (v5 timing). lab-4: 179 (v5 timing). lab-2: idle. lab-4: 169 parked (obsolete). wt-a029 (main 4a55a18) is checked out on d1, lab-2 and lab-4. lab-5: queue STOPped (leave it). lab-3: no gcc.
- **No computational runs on the laptop** (Aniruddh). Allowed on the laptop: syntax-only compiles (stub `build_info.hpp` in scratchpad `syn/`) and model projections.
- lab-4 copies go through ssh pipes (`ssh host 'cat > f' < f`, then check md5); scp hangs there. Remote `tail` needs `-n N`.
- Watcher: `bash <scratchpad>/watch5.sh` in the background; it exits on any job end.
- Copy back: `ssh host 'cd ~/bespoke-solvers/results && tar cf - --exclude="*.bin" DIR' | tar xf - -C results/`. Run `results/redact_host.py <dir>` before `run add`.

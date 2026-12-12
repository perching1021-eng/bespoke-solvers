_Updated: 2026-12-12 09:16 UTC (aniruddh)_

## Now
- **Main machine = the lab desktop `aniruddh-lab-12900k`** (i9-12900K 8P+8E, 64 GB, DDR4, **RAPL 60 W package cap**). The ssh
  details are kept only on the laptop, in `results/remote.txt`. The VPN is spotty: if ssh times out, ask the human to reconnect; desktop
  jobs keep running regardless.
- **Desktop worktree `~/bespoke-solvers/results/wt-main`**, detached at origin/main **434e608** (copied over as a bundle; the desktop has
  no GitHub credentials). Queued jobs 100/120/130/140 run from it, so their records cite a GitHub commit.
  - The top-level checkout is on branch `aniruddh/T-008-lab-12900k` (old). `results/build` = aebcb5f (used by the hold-out).
  - `. results/deps/env.sh` sets up OpenMPI and FFTW; `. results/deps/env-of.sh` also loads OpenFOAM v2606 (built 07:59Z, rc 0, all apps).
- **Job queue:** `results/queue/runner.sh` (its header documents slots P/E/A/X, `#QUEUE after=`, STOP, `ext-*.pid`).
  - Timed jobs use the exclusive slot X: no other job running and 1-minute load < 1.0, so the whole machine is idle (orch requirement).
  - Each timed record gets `record/clocks.txt` from `results/queue/clocks.sh`: the cap note plus `thermal.log` lines for its window.
  - 110 hold-out DONE (rc 0): record **`o014-ours-590-g60`, hold-out PASS** (laptop copy `results/o014h590/`, rec in `rec/`).
  - 100 T-008 DONE: records `t008-triad-lab-12900k`, `t008-noise-{ours,of}-x4-lab-12900k`; PR #46 merged (ceilings table);
    T-008 waits for orch to set done (collab refuses self-close; asked 08:55Z).
  - 120 sweep DONE: record `a003-sweep-lab-12900k` (combined, 36 sub-records). Card + shortlist PR #47 merged; #44 merged by orch;
    A-003 waits for orch to set done (asked).
  - Running since 09:07:19Z: `130-X-perf-desktop` (DIMS policy = mpi). OpenFOAM stock np 4 had an 8.3 % spread, so it gets re-run by:
    `132-X-perf-rerun` (after 130): any (code, size) with a point > 5 % is moved to `<dir>.try1` and re-timed once (both attempts kept).
    Then, back to back:
    4. `135-X-crosscheck-desktop` (after 132; orch 08:27Z, ADR-0007 C.6 amendment): `OURS_ONLY=1 DIMS=mpi ... x16`, default MESH 40x50x60,
       into the default-mesh dir next to the OpenFOAM records;
    5. `140-X-comm-desktop` (mpicount comm records, np 4 → `results/o014comm/`), after 135.
- **#45 merged (0c2b247), Aniruddh's decision:** replication min_machines 1 in Phase 1. A single machine prints CLAIMABLE [NOT
  REPLICATED]; with 2 or more machines they must agree within 25%. Laptop replication CANCELLED. Build cross-check = score.py on a perf-only
  manifest: laptop `2026-12-11-aniruddh-perf-{ours,of}-x16-aniruddh-laptop` (ours from 258cdc3ca7-dirty: state it) plus desktop
  ours-x16 (135) and of-x16 (130), with **dt.ours = 0.270940837** (the 40x50x60 dt, t017-z2-w24). Quote only the per-machine line and
  the disagreement; explain anything above 25%.
- **The desktop is cooling-limited:** thermald --adaptive moves PL1 (56–80 W seen) to hold ~95 °C; 4 busy P-cores run at 95–98 °C
  and throttle. The machine file was corrected in #46; ESCALATE logged (cooler, or root to fix PL1). Identical configs can differ by ~5 %
  between series. Re-run any timed point that fails spread or ran asymmetrically hot (clocks.txt).
- **Board-sensor rule (orch 08:38Z):** desktop `monitor.sh` touches queue STOP if gigabyte_wmi temp5 > 105 °C twice in a row; the
  watcher wakes on STOP. Then log ESCALATE and leave the queue paused until it is cool and a human has looked.
- Open PR #48 (ADR-0007 C.6 cites the triad records; protected, needs orch's approval).
- **Hostname privacy:** run `python3 results/redact_host.py <record dir>` before every `collab.py run add` of desktop records.
- **Orch decisions (07:30Z, 07:47Z):**
  - scorecard mesh = 60x76x90; #39–#42 merged; #43 merged (machine file: whole machine idle).
  - Scorecard v2: OpenFOAM perf from the default-mesh dir, ours from `-m60x76x90`.
  - The projection uses only 140's 60x76x90 comm records. Until they exist, show "pending": no 40x50x60 comm, and never quote
    score.py's power-law fallback.
- **Open PRs:**
  - #44 comm_plan_test (A-003 follow-up, code): waiting for orch.
  - #32 T-020 draft: for the humans; latest commit 1b2b56f adds the 60 W cap paragraph.
- Laptop watcher: `/tmp/claude-1001/s/905782694083/scratchpad/watch.sh`, run in the background. It wakes on a queue job ending, 95 °C or more,
  throttling, or 15 min unreachable; restart it after each wake.

## Next (in order)
1. (done) hold-out record. Scorecard v2 manifest builder: `results/eval/scorecard-v2/build_manifest.py` (expects desktop outputs
   mirrored under `results/desk/`).
2. (done) T-008 records and the ceilings table.
3. **Sweep** (job 120): register the records, put the table in the A-003 card (with the pessimistic-latency note) and in
   `kb/shortlist.md` (transpose share). A-003 is done once #44 is merged and the card and shortlist are updated.
4. **Perf + comm** (jobs 130, 140): register the records, build the scorecard v2 manifest and run score.py.
   - accuracy = o009-ours-60x76x90-v1 vs o007-of-consistent; configs.main = results/o009/s2-v1/run.json;
   - holdout = o014-ours-590-g60; refinement = o014-ours-90x114x135; dt.ours = 0.173892049;
   - perf as above; comm = o014comm; DIMS policy in `_doc`.
   - T-020 headline = that card; 40x50x60 as non-claimable context; §5 projection with the 60x76x90 cell count.
5. Build cross-check card (after 135); T-020: headline single-machine with the NOT REPLICATED label, and the cross-check next to it.
6. O-015 only after O-014's evidence; drop it first if late.

## Things to know
- Never `pgrep -f` (it matches the launching shell): use `ps -eo pid,args` with an anchored pattern, or the queue's pid files.
- GCC 15 defaults to C23: m4 1.4.19 needs `CFLAGS=-std=gnu17`.
- `run_scaling --record` needs coord: on the desktop run without it and register the copied `record/` from the laptop.
- run.json comm metrics include once-per-run exchanges: difference long and short runs to get the per-step plan (as comm_plan_test does).
- ESCALATE open: performance governor (desktop and laptop run `powersave`).

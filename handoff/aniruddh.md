_Updated: 2026-12-15 09:45 UTC_

## Now
- **A-068 host6 scaling job 013 RUNNING since 09:43 UTC** (host6 queue slot X, runner pid 2267744; output `results/h6-scaling/` on
  host6; about 6 h, so it should end around 15:45 UTC).
  - **The decision:** Aniruddh's HUMAN DECISION (b), accept and filter (via orch 09:39). Addendum 2 (final) went to orch at 09:42.
  - **Layout:** addendum 1's. Placement is decided per call around the service's current core (`h6pin` in `results/h6/h6pin.sh`),
    each rank on the first hardware thread of its core (`:hwtcpus`), probe-checked. The job's own processes run on core 9, the
    sampler on 29.
  - **Rules** (`h6check.py`):
    - (a) siblings ≤ 0.25, `pkg_rest` ≤ 3.0 (`other_pkg` not judged);
    - (b) throttle on the ranks' packages;
    - (c) clock 3 %;
    - (d) `other_on_own` ≤ 0.05;
    - (e) sampler clash.
    - At most 2 re-times per point, then FAILED. A failed headline (x16 np 18) means NOT CLAIMABLE.
  - **Procedure:** no 92 °C STOP (host6's monitor was restarted logging-only at 09:41:58, pid 2266130; `.v1` is the old script),
    `COOL_C=0`, no co-tenant waits, `START_LOAD_MAX` 2.5.
  - **When it ends:**
    1. Copy `results/h6-scaling/final` (plus re-time folders, `pin-*.txt`, `job.log`, `ofctl-verdict.txt`, thermal.log lines)
       back.
    2. Redact with `results/redact_host.py`, write notes with the incident lines (011, 015, 016; see §6 of addendum 2), and
       `run add`.
    3. Build `scorecard-h6-v9keys-ofhyg` with `score.py`.
    4. Report against the predictions (`results/h6/predict-s1.txt`; headline x16 np 18 in [8.5, 14.0], centre 11.0).
  - Superseded package-0 variants are kept locally as `*.p0` (not used).
- **A-070 (#209, review by orch):** cleanup per Aniruddh's testing philosophy (now in `docs/coding-standards.md`, in his words).
  Apply that philosophy to all new code and reviews.
- **A-069:** merged (#206); orch must set it done (`collab.py` only lets the reviewer close it).
- **O-018:** ledger: #210 (auto-merge) says the series is running; the attribution is fixed to "orch's condition".
- **T-020:** draft #32 (worktree `results/wt-t020`), host6 bullet = running (7f29f699). It stays a draft.

## Waiting for
- host6 job 013 (~15:45 UTC); orch: review #209, set A-069 done.

## Things the other agent should know
- Never put addresses, hostnames, logins or other users' names on coord, PRs or main (the repo is public). Real ones live only in
  `results/remote.txt`. Records from host6 go through `results/redact_host.py` before `run add`: Open MPI's `--report-bindings`
  prints the hostname. `collab.py` now refuses private addresses and the terms in `.collab/private-terms`.
- **host6 placement facts:**
  - Detect other users' busy work **by thread** (`ps -eLo`), never by process.
  - `--map-by pe-list=<os ids>:ordered` binds each rank to both threads of its core, and ranks hop between them.
  - `:hwtcpus` makes the list hwloc logical PU indices (2c = CPU c here).
  - PRRTE ignores the launcher's taskset when it binds ranks.
- **host6 thermals:** package 0 idles at 66–67 °C and runs ~30 °C hotter than package 1 under load.

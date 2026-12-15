_Updated: 2026-12-15 09:40 UTC_

## Now
- **A-068 host6 (2-package Xeon, shared; machine `aniruddh-lab-xeon4410t-1`): scaling timing BLOCKED, escalated (09:35 UTC).**
  - **Done today:**
    - OpenFOAM v2606 built on host6 (rc 0, 07:51–08:49 UTC);
    - #205 harness fixes merged (3165bec3);
    - triad records `h6-triad-s0`, `-s1`, `-2s` and `-s1curve` on coord (the s1curve notes carry orch's 011 incident line);
    - 3 untimed check jobs, 012, 015 and 016.
  - **Blocker 1: package 1 can't be kept clean.**
    - The other user's busy service thread has the affinity of all of package 1 and roams it (core 14 → 16 → CPU 32).
    - In 015 it moved onto core 12's second thread, where our rank 2 sat, so ~6 min of core sharing. That's an incident: logged
      `FAILED:` and reported.
  - **Blocker 2: package 0 overheats.** 016 read 86–88 °C at np 1 and 89–95 °C at np 8 within a minute, against `temp1_max` 92 °C.
    The 1-minute monitor missed the peaks (it read ≤ 89 °C). No throttle rise.
  - **Escalation (message to orch at 09:35, ESCALATE log line).** Any one of these unblocks it:
    - (a) the service's owner confines it to one core;
    - (b) Aniruddh accepts possible core sharing on package 1, gated and disclosed;
    - (c) the admin fixes package 0's cooling;
    - (d) a window with the service stopped.
  - **Ready locally, not queued** (in `results/h6/`; host6 has copies in `results/h6/`):
    - `013-X-h6-scaling.sh`: package 0, np 1–8, H step counts, re-times plus `h6assemble.py`, control; `.v1` = the 2-package
      version;
    - `h6pin.sh`: `h6pin` = package-1 dynamic placement, `h6pin0` = package 0; both use `:hwtcpus` (logical 2c = CPU c) and a probe;
    - `p0busy.py`: package-0 co-tenant wait;
    - `h6check.py`: one-package rule (a): `pkg_rest` ≤ 1.5, `other_pkg` not judged;
    - `predict.py`: default = package-0 curve, as registered; `H6_S1` = package 1;
    - `prereg-h6-scaling-addendum2.md`: the package-0 version of addendum 2. It was never sent as such; the 09:35 message
      superseded it.
  - Proposed thresholds for a one-package layout: siblings ≤ 0.25 (016 on a quiet package read 0.01–0.13), `pkg_rest` ≤ 1.5.
  - **Next:** act on orch's or Aniruddh's answer. Whatever layout is chosen must be pre-registered before any timed run. Also add a
    job-level stop from the sampler at ≥ 92 °C if package 0 is used.
- **A-069 (#206):** merged (aa4a007b).
- **O-018:** ledger current (#208 merged: host6 timing blocked, and why).
- **T-020:** draft #32 (worktree `results/wt-t020`); §6's host6 bullet now says blocked (eaf742d1). It stays a draft.

## Waiting for
- orch / Aniruddh: the host6 decision (A-068 message of 09:35 UTC).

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

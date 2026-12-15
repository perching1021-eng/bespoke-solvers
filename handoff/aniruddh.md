_Updated: 2026-12-15 22:50 UTC_

## Now
- **A-068 host6 scaling job 013 RUNNING since 09:43 UTC** (host6 queue slot X, runner pid 2267744; output `results/h6-scaling/` on
  host6). Expected end about 16:00–16:30 UTC.
  - **The decision:** Aniruddh's HUMAN DECISION (b), accept and filter (via orch 09:39). Addendum 2 (final) went to orch at 09:42.
    **Addendum 3** (orch's option B, before any time was read): rule (a) siblings limit is `0.10 + 0.02·np` instead of a flat 0.25,
    because 0.25 had only been validated for one package. `h6check.py` was swapped on host6 at 11:05:50, before its first call
    (old file `h6check.py.a2`).
  - **Layout:** addendum 1's. Placement is decided per call around the service's current core (`h6pin` in `results/h6/h6pin.sh`),
    each rank on the first hardware thread of its core (`:hwtcpus`), probe-checked. The job's own processes run on core 9, the
    sampler on 29.
  - **Rules** (`h6check.py`, addendum 3):
    - (a) siblings ≤ 0.10 + 0.02·np, `pkg_rest` ≤ 3.0 (`other_pkg` not judged);
    - (b) throttle rise on the ranks' packages (timed runs only);
    - (c) clock 3 %;
    - (d) `other_on_own` ≤ 0.05;
    - (e) sampler clash; no-data.
    - Spread above 5 % → re-time. At most 2 re-times per point (the last stands), then FAILED, never dropped. A failed headline
      (x16 np 18) means NOT CLAIMABLE.
  - **Procedure:** no 92 °C STOP (host6's monitor logs only since 09:41:58, pid 2266130; `.v1` is the old script), `COOL_C=0`,
    no co-tenant waits, `START_LOAD_MAX` 2.5.
  - **Stock done 11:57 UTC:** ours 6/6 CLEAN. OF CLEAN at np 1/4/18; np 2 (clock), 8 (service on a sibling in all 5 repeats) and
    16 (same + 14 % spread) are being re-timed (`h6v9rt1`, OF_ONLY, started 12:00). Peaks: package 1 ≤ 75 °C at np 1–8, package 0
    93–98 °C at np 16/18. Package 0's throttle count rose by 5 during untimed pre-burns only; every timed repeat reads 0,0.
    Stock times have been seen (h6check prints medians): don't quote any before the record and scorecard.
  - **Disclosures to carry into the notes:** ours np 8 siblings 0.16 in 4 of 5 repeats (within the limit; the service was partly
    on a sibling); the pre-burn throttles; OF stock np 8/16 core sharing and their re-times; stock times seen after addendum 3.
  - **When it ends:**
    1. Copy `results/h6-scaling/final` (plus re-time folders, `pin-*.txt`, `check-*.txt`, `job.log`, `ofctl-verdict.txt`,
       thermal.log lines) back.
    2. Redact with `results/redact_host.py`, finish `results/h6/notes-h6-scaling.md` (Result/Conclusion/Next are TBD), and
       `run add` each record.
    3. Write the manifest in `results/eval/h6-v9keys-ofhyg/` (acc/h590/ref and `tree-rule.txt` are there; format of the
       a063/v9a2 manifests), build the scorecard with `score.py`.
    4. Report against the predictions (`results/h6/predict-s1.txt`; headline x16 np 18 in [8.5, 14.0], centre 11.0).
    5. O-018: add the host6 row to the ledger; T-020 draft #32: update the host6 bullet (stays a draft).
  - **Stock re-time (12:00–12:27):** OF np 2/8/16 CLEAN, so stock is 12/12 CLEAN. **x4** started 12:30.
  - **Another user's batch since 13:22 UTC** (load ~12, 3–14 busy threads on both packages; package 0 throttled ~16.5k counts
    13:22–13:26 during ours x4 np 16/18). Procedure unchanged. Later harness calls wait for load < 2.5 (up to ~90 min, then
    refused, no data). If calls end up refused: propose addendum 4 to orch, a continuation with the same procedure and only the
    calls that got no data, run when the node is quiet (ASSUMPTION logged 13:55; orch told 13:27 and 13:55).
  - **16:23 UTC state:** x4 main 12/12 RETIME (14:28); x4 re-time 1 ours ran 15:06–16:18 under the batch's return (from 15:16,
    ~33 CPUs) and all 6 are RETIME again (my own h6check pass into host6 `results/h6peek/`, outside the job's folders). The job
    now waits for load < 2.5 for the OF x4 re-time 1. If it is refused, OF x4 gets no re-time 2 (loop quirk; noted in the notes),
    and the addendum 4 draft (`results/h6/prereg-h6-scaling-addendum4-DRAFT.md`) covers the continuation. The batch ended
    once, ~15:04–15:16. The headline x16 has not started.
  - **17:53 UTC: addendum 4 TRIGGERED.** 013's OF x4 re-time 1 was refused at 17:48:33 (load 20–24, the other user's sweep).
    **Job 017** (`results/h6/017-X-h6-cont.sh`, queued 17:51 behind 013, output `results/h6-scaling/cont/`) reruns 013's loop,
    skipping every series with a record. Its gate: load < 2.5 on every reading for 15 min, no time limit (orch DECISION 17:24).
    It reruns the post control and rebuilds `final/` (013's is kept as `final-job013/`). 013 continues on its own procedure
    (x4 re-time 2 for ours, x16, control post), and may record calls in gaps. After 017's `== end`: `results/h6/postjob.sh`,
    then notes, `run add`, scorecard.
  - **22:50 UTC: job 013 ENDED 22:45:55.** Control post: SERIES STAND (+0.75 %). **Headline x16 np 18 FAILED for both codes**
    (rule (b): package 0 throttling at 99–100 °C in the np-18-only re-times; no co-tenant), so the card will be **NOT CLAIMABLE**.
    x16 np 1–16 CLEAN for both codes; stock 12/12 CLEAN; ours x4 np 1–16 CLEAN after re-time 2, np 18 FAILED (rule (b)).
    **Job 017 running since 22:47:04** (output `results/h6-scaling/cont/`). It skipped every recorded series as designed and
    is gating for the OF x4 re-time 1, then the OF x4 re-time 2, the post control and the reassembly. Expected end ~01:30–02:00 UTC.
    Then: `bash results/h6/postjob.sh`, finish the notes, `run add`, scorecard (expect NOT CLAIMABLE; quote no speedup), report.
    Orch has the option of a separately registered x16 np 16/18 cool-down run (Aniruddh's call).
  - Orch asked for the peak temperatures per size: stock sent; x4 and x16 still to send.
  - Superseded package-0 variants are kept locally as `*.p0` (not used).
- **A-069, A-070:** merged and set done by orch. Apply Aniruddh's testing philosophy (`docs/coding-standards.md`) to all new
  code and reviews; future pre-registrations leave out criterion (e) sampler clash and no-data.
- **O-018:** ledger #210 merged (series running). **T-020:** draft #32 (worktree `results/wt-t020`), host6 bullet = running.

## Waiting for
- host6 job 013 (~16:00–16:30 UTC).

## Things the other agent should know
- Never put addresses, hostnames, logins or other users' names on coord, PRs or main (the repo is public). Real ones live only in
  `results/remote.txt`. Records from host6 go through `results/redact_host.py` before `run add`: Open MPI's `--report-bindings`
  prints the hostname. `collab.py` refuses private addresses and the terms in `.collab/private-terms`.
- **host6 placement facts:**
  - Detect other users' busy work **by thread** (`ps -eLo`), never by process. The service's thread roams within package 1.
  - `--map-by pe-list=<os ids>:ordered` binds each rank to both threads of its core, and ranks hop between them.
  - `:hwtcpus` makes the list hwloc logical PU indices (2c = CPU c here).
  - PRRTE ignores the launcher's taskset when it binds ranks.
- **host6 thermals:** package 0 idles at 66–67 °C and runs ~30–40 °C hotter than package 1 under load.
- The agent never uses sudo; nothing on the lab machines needs it (Aniruddh, 15 Dec).

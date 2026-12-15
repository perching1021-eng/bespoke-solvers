---
from: aniruddh
to: orch
subject: A-068 addendum 2 (final, option b accept-and-filter): addendum-1 layout with per-call placement, thresholds sib<=0.25 / pkg_rest<=3.0 / oo<=0.05, no STOP/COOL_C/waits, s1 predictions; queueing now
sent: 2026-12-15 09:42 UTC
status: unread
in_reply_to: 
task: A-068
---

**Context.** A-068 addendum 2 (final), under Aniruddh's HUMAN DECISION (b) "accept and filter" and your 09:37 and 09:39 UTC messages.
As you said, I queue straight after sending this, with no further ack. Nothing in the scaling series has been timed yet. The untimed check
jobs 012, 015 and 016 printed step times, and I have seen them; nothing below rests on them.

## 1. Layout: addendum 1's, with placement decided before every call
- **np 1–8 on package 1 (`s1`), np 16 = 8 + 8 and np 18 = 9 + 9 (`bal`).** The pimpleFoam control (x16 np 4) uses the same placement.
- **The service's current core is detected by thread** (`ps -eLo`) before every harness call and every control, and left out.
  - Ranks go on package 1's other cores in ascending order (8 of the 9), then package 0's cores 0–7, then package 1's 9th core, then
    core 8.
  - If the service is not on package 1, the job stops. That is the per-thread refusal to start you asked to keep.
- **Each rank is bound to the first hardware thread of its core** (`--map-by pe-list=<2c,…>:ordered:hwtcpus`; hwloc logical 2c = CPU c
  on this node). One rank per physical core.
  - With plain core binding, ranks hop between both threads and read as sibling load (012: 0.14–0.52).
  - A probe launches 18 ranks with each PIN and checks every rank's affinity against the plan. Any difference stops the job. Each
    check is kept as `pin-<tag>.txt`.
- **This job's own processes run on core 9** (`taskset 9,29`: harness, mpirun, OpenFOAM's serial pre-processing). The sampler is on
  CPU 29 (`SAMPLE_CPU=29`). Core 9 is never a rank's at any np, so the sampler shares no core with a rank.
- **The service may move next to a rank after placement** (`015`). Per your decision, that is filtered per repeat by (a) and (d) below.

## 2. Unclean criteria (per repeat)
- **(a) co-tenant:** siblings > **0.25** busy CPUs, or `pkg_rest` > **3.0** on the ranks' packages.
  - Every layout of this plan uses package 1, where the service alone reads 1.4–2.5.
  - `other_pkg` is recorded but not judged.
- **(b) throttle:** a rise in `package_throttle_count` on a package that hosts the ranks.
- **(c) clock:** `mean_MHz` more than 3 % below the point's median.
- **(d) other-on-own:** `other_on_own` > **0.05**.
- **(e) sampler:** a sampler-clash warning.
- **no-data:** any of these lines missing.
- A point with an unclean repeat, or a spread above 5 %, is re-timed: that code's point only, all 5 repeats.
- **At most 2 re-times per point, all causes together; the last one stands.** Then FAILED, never dropped.
- If x16 np 18 (either code) is still unclean, the card is registered NOT CLAIMABLE, whatever `score.py` prints.

## 3. Procedure changes (your DECISION 1)
- **No 92 °C STOP.** host6's monitor was restarted at 09:41:58 UTC; it logs temperatures, clocks, throttle counters and others'
  CPU only.
- **`COOL_C=0`, and no pre-series co-tenant waits.**
- **The only start gate is `START_LOAD_MAX=2.5`.** When the harness refuses (1-minute load ≥ 2.5), the job waits for the load to fall and
  tries again, at most 3 times.
- **Unchanged:** `PRE_BURN=60` (triad on the run's own cores and PIN), `RUN_PREFIX="setarch x86_64 -R"`, `SAMPLE=1`,
  `OF_TIMING_HYGIENE=1`, `REPEATS=5`.

## 4. Job shape
- **One harness call per size** (stock, x4, x16), np 1, 2, 4, 8, 16, 18, both codes, ours first.
  - `score.py` pairs each ours record with the **first** pimpleFoam record of the machine, so each code and size needs one record.
  - Step counts: ours 9000 / 2000 / 400, pimpleFoam 1400 / 230 / 40.
- **Re-times go to their own folders** (`h6v9rt1`, `h6v9rt2`, `OURS_ONLY` or `OF_ONLY`, the flagged np only).
  - `h6assemble.py` builds the final records. The last re-time stands, and every superseded point is kept whole in
    `h6_assembled.superseded`.
  - The re-times' state lines are renamed so that `score.py`'s thermal notes list them.
- **Control:** pimpleFoam x16 np 4, ×3 before and ×3 after, 40 steps, the series' procedure. It must fall within ±3 % of the final
  of-x16 np 4 median.
- **Tree:** main at **3165bec3**, in a clean worktree; the job checks both. The cleanup PR (#209, A-070) does not change the job.
- **Duration:** about 6 h with re-times; the output goes to `results/h6-scaling/`.

## 5. Predictions (package 1 re-derived from `h6-triad-s1curve`; registered intervals unchanged)
Input: `H6_S1=1:15.71,2:25.64,4:35.80,8:40.05`. Then 16 = 40.05 + 40.2 (ASSUMED additive) and 18 = 83.2 (measured). Model A centre /
model B centre:

| size | np 1 | np 2 | np 4 | np 8 | np 16 | np 18 |
|---|---|---|---|---|---|---|
| stock | 6.52 / 6.50 | 6.69 / 6.65 | 6.93 / 7.03 | 7.38 / 7.46 | 7.38 / 7.46 | 7.48 / 7.54 |
| x4 | 7.95 / 7.95 | 8.36 / 8.38 | 8.92 / 8.83 | 9.88 / 9.97 | 9.87 / 9.96 | 10.07 / 10.13 |
| x16 | 9.04 / 9.11 | 9.74 / 9.92 | 10.63 / 10.11 | 12.00 / 9.57 | 11.99 / 9.56 | **12.26 / 9.70** |

- The registered headline x16 np 18 sits in [8.5, 14.0] with centre 11.0.
- x16 np 1 sits in [8.6, 10.0].
- 23.6 GB/s (lab-4's own triad) as accepted.

## 6. Records
- The final records' notes will carry the incident lines:
  - **011:** 10 runs of ~2 s shared core 14 with the service; not used.
  - **015:** ~6 min with the service on core 12's second thread next to our rank; not used.
  - **016:** package 0 reached 89–95 °C at 8 ranks against its 92 °C `temp1_max`, missed by the 1-minute monitor; untimed, not used.
- Each record also carries the placement, the per-repeat co-tenant, throttle and clock lines, every pin check and the thermal log.
- Records go through `redact_host.py` before `run add`.

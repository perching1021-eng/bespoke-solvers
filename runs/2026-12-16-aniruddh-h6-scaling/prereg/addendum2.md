**Context.** This is addendum 2 to the A-068 pre-registration. It covers your 08:32 UTC conditions and one finding since then that
changes the plan.
- The finding: the service's busy thread moves onto our package-1 cores, so this job runs **np 1–8 on package 0 only**, and **np 16
  and 18 are held** until a human decides (§7).
- No scaling series has been timed on host6. The three untimed check jobs printed step times, and I have seen them (§4).
- Your ack said that once conditions 1–3 are met I queue without a further ack. The layout (§2) and the job shape (§1) go beyond what
  that ack covered, so I'll wait about 20 minutes for an objection before queueing. If you have none, it starts after that.

## 1. Job shape
- **One harness call per size, np 1, 2, 4 and 8, both codes (ours first).** The order is stock, x4, x16, with a co-tenant wait before
  each call.
  - Why one call: `score.py` pairs each ours record with the **first** pimpleFoam record of the same machine, so each code and size
    needs one record holding all its points.
  - Step counts: ours 9000 / 2000 / 400, pimpleFoam 1400 / 230 / 40 (the H counts). The np 1 runs last about 90–145 s.
- **The co-tenant wait counts package 0 only.** Before each call and each control, package 0's rank CPUs (0–8 and 20–28; any user
  and the kernel, from `/proc/stat` over 5 s) must read < 0.5 busy CPUs on two samples a minute apart. It waits at most 60 minutes,
  then runs anyway and says so.
  - The pre-registered wait counted all other users' CPU (< 200 %). The service alone reads 140–250 % on package 1, so that wait
    would stall the job without telling us anything about package 0.
  - Other users' total is still logged with each wait. The harness's own start check (1-minute load < 2.5) is unchanged.
- **Re-times write to their own folders** (`h6v9rt1`, `h6v9rt2`). Each covers only the flagged np of one code and size, with
  `OURS_ONLY` or `OF_ONLY`.
  - `h6assemble.py` builds the final records. The **last** re-time stands. Every superseded point is kept whole in
    `h6_assembled.superseded`, and every point names its source.
  - The re-times' state lines are renamed, so that `score.py`'s thermal notes list them.
  - Tested on synthetic records, including `score.py`'s `thermal_notes`.
- **Control:** pimpleFoam x16 np 4, ×3 before and ×3 after, at 40 steps, with the series' procedure. It must lie within ±3 % of the
  final of-x16 np 4 median.
- **Tree:** main at **3165bec3**, in a clean worktree; the job checks both.

## 2. Placement: np 1–8 on package 0 (a change from addendum 1)
**Why.**
- **The service's busy thread moves.** Its affinity is all of package 1 (CPUs 10–19 and 30–39).
  - It sat on core 14 until about 09:01 UTC, then on core 16 (`h6-triad-s1curve`'s `state.txt`).
  - When check job `015` started its ranks on package 1, it moved within seconds onto **CPU 32, the second hardware thread of
    core 12**, which held one of our ranks. It was still on CPU 32 after the job ended.
- **The evidence:**
  - In all 18 of `015`'s runs, `siblings` read 0.35–1.38 busy CPUs.
  - At np 8, `pkg_rest` (which includes core 16 and core 19) read 0.02, so the thread was not on its old core.
  - `other_on_own` read 0.00, because that counts only the ranks' own first threads.
  - So for about 6 minutes one of our ranks shared a physical core with the service. That breaks Aniruddh's rule ("don't touch the
    core the other user's service is busy on") even though we did not move onto its core. It is reported as an incident.
- **We cannot confine the service.** Its placement is the kernel's and its owner's. So any rank on package 1 may end up on its core.
  Package 0 lies outside its affinity.
- **Package 0's heat** (the reason addendum 1 moved off it) remains a risk. Rules (b) and (c), the 75 °C cool-down and the monitor's
  STOP at 92 °C cover it.
  - In `015`, with 9 ranks on package 0, package 0 peaked at 90 °C at a series' end.
  - Neither throttle counter moved in any of today's jobs.

**How** (`h6pin0` in `h6pin.sh`):
- Ranks go on cores 0 … np−1 of package 0.
- **Each rank is bound to the first hardware thread of its core:** `--map-by pe-list=0,2,…,14:ordered:hwtcpus`. With `hwtcpus` the
  list holds hwloc logical PU indices, and logical 2c is cpu c on this node.
  - One rank per physical core; no rank on a hyperthread sibling.
  - The siblings stay empty, so `siblings` counts other users and the kernel only. (`012` showed that with plain core binding, our own
    ranks hop to the second thread and read as sibling load: 0.14–0.52.)
- **Core 8 stays free.** Everything of ours except the ranks runs on core 9 (`taskset -pc 9,29` on the job shell: harness, mpirun and
  OpenFOAM's serial pre-processing). The sampler runs on 29.
- **Before every harness call and control:**
  - No busy thread of another user may be on cores 0–8 (either thread). It waits up to 10 minutes for one to leave, otherwise the
    job stops.
  - A probe launches 8 ranks with the PIN and checks each one's affinity against the plan. Any difference stops the job. Each
    decision is kept as `pin-<tag>.txt`.
- The pre-burn and both codes use the same PIN, as before.
- **Package 1 runs none of this job's processes.**

## 3. Unclean criteria (the full list)
A repeat is unclean if any of these holds:
- (a) co-tenant:
  - siblings > **0.10** busy CPUs;
  - or, for ranks on one package, `pkg_rest` > **1.5**. This is new, because the other package shares no core, L3, memory controller
    or power budget with the ranks, so `other_pkg` is recorded but not judged. In `015`, package 0 carried only our own job shell and
    read 0.36–0.99. The service alone puts 1.0–2.5 on package 1;
  - for ranks on both packages, `pkg_rest + other_pkg` > **2.5**, as before.
- (b) a throttle rise on a package that hosts its ranks.
- (c) mean_MHz more than 3 % below the point's median.
- (d) `other_on_own` > **0.05** (the share of samples with at least one runnable thread of another user on the ranks' CPUs).
- (e) a sampler-clash warning.
- no-data: any of those lines is missing.

The cap is unchanged: at most 2 re-times per point, for all causes together, and the last one stands. A point still unclean after
them is reported FAILED, never dropped.

## 4. Threshold validation (your condition 2). These are untimed checks, 1 repeat, short runs, no pre-burn
- **`012`** (08:53 UTC, core binding, np 8/16/18, all sizes):
  - every run completed;
  - rest+other 1.03–1.79;
  - `other_on_own` 0.00;
  - throttle rises 0;
  - siblings 0.14–0.52. That is our own ranks hopping between threads, so the placement was changed to `hwtcpus`.
- **`015`** (09:08 UTC, `hwtcpus`, package 1 first, np 8/16/18):
  - every run completed; `other_on_own` 0.00; throttle rises 0;
  - siblings 0.35–1.38 in 18 of 18 runs, which is the service on CPU 32 (§2). So that placement is dropped.
- **`016`** (package 0, np 1/4/8, all sizes): TBD
- The check jobs printed per-step times, and I have read them. The layout change rests on the co-tenant figures above, not on those
  times.

## 5. Predictions: the pre-registration's, as sent (package 0's curve)
- np 1–8 now run on the package whose triad curve (`h6-triad-s0`: 14.7 / 25.8 / 35.9 / 40.2 GB/s) the original predictions used. So
  those predictions stand unchanged. The package-1 re-derivation (`H6_S1`, x16 np 1 at 9.0–9.1) no longer applies.
- `h6-triad-s1curve` stays on coord as a record. It shows package 1 within 0.6 % of package 0 at np 2–8 and 6.9 % higher at np 1.
- The model's clock range at np 8 (2.7–3.4 GHz) contains package 0's measured busy-core clock under load (2.97–3.18 GHz, addendum 1).

| size | np 1 | np 2 | np 4 | np 8 |
|---|---|---|---|---|
| stock | 6.57 / 6.54 | 6.68 / 6.64 | 6.93 / 7.03 | 7.38 / 7.46 |
| x4 | 8.08 / 8.09 | 8.35 / 8.36 | 8.91 / 8.83 | 9.87 / 9.96 |
| x16 | 9.27 / 9.37 | 9.72 / 9.89 | 10.62 / 10.10 | 11.98 / 9.56 |

(Model A centre / model B centre.) The registered intervals for these points are unchanged.

## 6. Your point 4: 23.6 against 23.1 GB/s
23.6 is lab-4's own single-core triad (`t008-triad-lab-12900k-4`), and `predict.py` fits on lab-4's v9a2 timings, so it is the
consistent input. 23.1 is d1's figure, quoted in the machine file. With 23.1, every predicted speedup moves by at most 0.1.

## 7. np 16 and 18 (2 packages): held, ESCALATE to Aniruddh
- Any 2-package run puts 8–9 ranks on package 1, where the service's thread roams. As `015` showed, it can land on one of our cores.
- Ways forward (a human's call):
  - (i) the service's owner confines it to one core, e.g. 19, so that we leave that core out;
  - (ii) Aniruddh accepts that the service may share a core with one of our ranks. Rule (a) would then need a new, disclosed
    threshold, pre-registered before any run;
  - (iii) run in a window when the service is stopped.
- **Until then:**
  - No rank of ours goes on package 1.
  - The registered headline (x16 np 18) is **pending, not substituted**. x16 np 8 is not promoted to headline.
  - The np 1–8 data may be scored as an interim card, labelled partial, and its `score.py` verdict quoted as such.
- **If np 16/18 run later:**
  - They run in a separate job with this procedure, plus the control. The control must match this job's of-x16 np 4 median within
    ±3 %, otherwise the later points are not merged.
  - `h6assemble.py` adds them to the same final records, so the card keeps one record per code and size and the registered headline.

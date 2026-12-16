# Run: h6-v9keys-ofhyg-<code>-<size> (A-068, host6 2-package scaling, both codes; scorecard-h6-v9keys-ofhyg)

**Question:** How do our solver (v9 keys) and pimpleFoam (fair timing) scale from 1 to 18 ranks on one 2-package Xeon node, and what
speedup does `score.py` give there?

**Pre-registration (all before any timed run):**
- the pre-registration (08:16 UTC, 15 Dec) and addendum 1 (08:24 UTC);
- addendum 2 (09:42 UTC), sent under Aniruddh's HUMAN DECISION (b) "accept and filter" (~09:50 UTC, relayed by orch 09:39 UTC);
- orch's DECISIONs at 09:37 UTC: no 92 °C STOP, `COOL_C=0`, no co-tenant waits, and the thresholds below.

**Setup:**
- **Machine:** `aniruddh-lab-xeon4410t-1`: 2× Xeon Silver 4410T, 10 cores each, SMT on, DDR5 with 2 of 8 channels per package,
  gcc 11.4, Open MPI 5.0.11, FFTW 3.3.11, OpenFOAM v2606 built there.
  - It is SHARED. Another user's service keeps one thread busy, and its affinity covers all of package 1 (CPUs 10–19 and 30–39).
- **Tree:** main at 3165bec3, in a clean worktree. Release build, `-march=native`.
- **Ours:** D1 mesh 60×50×48 per box, `time.cfl 1.0`, and the v9a2 keys (`poisson.solver=mg mg_guess=zero mg_tol=0 mg_max_cycles=2
  mg_precision=mixed`, `momentum.reciprocal`, `projection.reciprocal`, `momentum.tendency_fp32`, `momentum.fused_stage`).
  - `run.dims=auto` with v9's node α/β (the 12900K's values, not re-measured here).
- **pimpleFoam:** `run_baseline.sh`, `OF_TIMING_HYGIENE=1`, stock numerics, dt 0.2.
- **Steps per run:** ours 9000 / 2000 / 400 and pimpleFoam 1400 / 230 / 40 (stock / x4 / x16), with 5 repeats.
- **Each repeat:** `PRE_BURN=60` (triad on the run's own cores), `RUN_PREFIX="setarch x86_64 -R"`, `SAMPLE=1` (`SAMPLE_CPU=29`),
  `COOL_C=0`, `START_LOAD_MAX=2.5`.
- **Placement** (`h6pin.sh`, copied here):
  - Before every harness call and every control, the service's busy thread is found by thread (`ps -eLo`), and its core is left out.
  - Ranks go on package 1's other cores (np 1–8), then package 0's cores 0–7 (np 16 = 8 + 8), then package 1's 9th core and core 8
    (np 18 = 9 + 9).
  - Each rank is bound to its core's first hardware thread (`:hwtcpus`), and a probe checks each rank's affinity (`pin-*.txt`).
  - This job's own processes run on core 9, the sampler on CPU 29.
- **Per-repeat rules** (`h6check.py`, copied here). A repeat is unclean on any of:
  - (a) siblings > 0.10 + 0.02·np (addendum 3) or `pkg_rest` > 3.0 busy CPUs (`other_pkg` is recorded, not judged);
  - (b) a throttle-counter rise on a package hosting the ranks;
  - (c) `mean_MHz` > 3 % below the point's median;
  - (d) `other_on_own` > 0.05;
  - (e) a sampler clash;
  - no-data.
  - A point with an unclean repeat or a spread > 5 % is re-timed, at most twice; the last re-time stands (`h6assemble.py`), and
    superseded points are kept in `h6_assembled.superseded`. Then FAILED, never dropped.
- **Control:** pimpleFoam x16 np 4, ×3 before and ×3 after, within ±3 % of the series.

**Addendum 3 (orch DECISION, 11:04 UTC, 15 Dec; no step time had been read):**
- **What changed:** the siblings limit in rule (a), from 0.25 to 0.10 + 0.02·np, for every layout of this job.
- **Why:**
  - At 10:54 UTC the ours-stock co-tenant lines (no times) read siblings 0.22–0.31 at np 16/18, while `pkg_rest` stayed at
    1.05–1.22, so the service was on its own core.
  - The kernel's own sibling load grows about 0.013–0.015 per rank on a quiet package: `016` read 0.01–0.03 at np 1, 0.03–0.05 at
    np 4 and 0.07–0.13 at np 8.
  - So 0.25 would have failed np 16/18 on kernel noise. It had been validated only at np ≤ 8 on one package, and addendum 2 applied
    it to every layout without data at np 16/18.
- **What the new limit does:** it is about 2× the quiet-node level at every np, and it still catches the service on a sibling for
  most of a run (`015`: 0.35–1.38).
- **When:** `h6check.py` was replaced on host6 at 11:05:50 UTC, before the job's first `h6check` call, so every re-time decision and
  the assembly use the new rule. The previous file is kept as `h6check.py.a2`.

**Addendum 4 (continuation; gate approved by orch DECISION at 17:24 UTC on 15 Dec, on the co-tenant report of 17:06):**
- **Trigger:** a job 013 harness call ends refused (`rc=3`: the 1-minute load stayed at or above START_LOAD_MAX 2.5 through
  three 30-min waits), so it records no data. The trigger depends only on whether a call ran, never on a time.
- **What runs:** job 017 (`017-X-h6-cont.sh`, queued after 013) runs 013's loop again and skips every series that already has
  its record. So it runs only the calls that recorded no data, into the same folders. Build, keys, NODE, steps, mesh, `h6pin`
  per call, sampler, pre-burn, prefix, h6check (addendum 3), re-time limits and `h6assemble` are unchanged. A series folder
  without a record (a crashed call) stops it.
- **The start gate (the one procedural change):** before each call, wait without a time limit until the 1-minute load has
  stayed under 2.5 on every reading for 15 min (readings every 20 s). Job 013 takes one reading and waits up to 30 min, three
  times. It changes only when a call starts. Why: the 15:04–15:16 UTC gap let 013's ours x4 re-time 1 start under load 2.2,
  and then the other user's sweep returned and spoiled the round.
- **Job 013 keeps its own procedure** for its remaining calls (orch: apply the gate to 013 only if possible without restarting
  it or editing its main script; it isn't, because its wait is inside the running script).
- **The control:** job 017 runs the post control again after its last call, because 013's post control ran before the
  series' last data. The verdict compares 013's pre control and 017's post control against the final of-x16 np 4.

**Incidents and untimed checks (none used as evidence):**
- **011** (08:51 UTC, triad): detection by process found the service's main thread instead of its busy thread. 10 runs of about 2 s
  each shared core 14 with the service before detection was fixed. Discarded and re-run as 014 (`h6-triad-s1curve`).
- **012** (08:53 UTC, untimed check, core binding): with core binding, ranks hop between their core's two hardware threads and read
  as sibling load (0.14–0.52). Placement changed to first-thread binding.
- **015** (09:08 UTC, untimed check): within seconds of the ranks starting, the service's thread moved onto CPU 32, the second
  hardware thread of core 12, where one of our ranks sat. About 6 min of core sharing (siblings 0.35–1.38 in 18 of 18 runs).
- **016** (09:20 UTC, untimed check, package 0 only): package 0 reached 89–95 °C at 8 ranks within a minute, against its 92 °C
  `temp1_max`. The 1-minute monitor read at most 89 °C. No throttle rise.

**Disclosures (job 013):**
- **Stock times were seen after addendum 3.** `h6check` prints each point's median, so the stock medians were on screen from
  11:57 UTC. No rule, threshold or step count changed after that, and none will.
- **Pre-burn throttles.** Package 0's throttle count rose by 5 (23471072 → 23471077, 11:52–11:55 UTC) during the untimed
  60 s pre-burns at np 16/18 of the stock size. Every timed repeat's throttle line reads rise 0,0, so rule (b) flags nothing.
- **ours stock np 8:** siblings 0.16 in 4 of 5 repeats, with `pkg_rest` about 0.2 lower: the service was probably on a sibling
  for part of each run. That is within the np 8 limit (0.26), so the point stands as CLEAN.
- **OF stock np 8 and np 16:** the service sat on the second hardware thread of one of our cores in all 5 repeats
  (siblings 1.01–1.28). Both were re-timed (`h6v9rt1`, 12:00–12:27 UTC), with np 2 (one repeat 4 % below the clock median).
  All three came back CLEAN on the first re-time: siblings at most 0.12 / 0.21 / 0.24 against limits 0.14 / 0.26 / 0.42,
  `other_on_own` 0, no throttle rise, package 0 at most 89 °C. The service stayed on core 12, which `h6pin` left out.
  The shared-core repeats were slower than the clean re-time (see `check-stock-main.txt` and `check-stock-rt1.txt`), which is
  what the filter is for.
- **x4 co-tenant batch (from 13:22 UTC):** another user started a batch of busy short-lived processes on both packages, on top of
  the service, including the siblings of rank cores and core 9. It peaked at 20+ busy threads from 13:22 to 13:25, then
  continued at 3–14 (1-minute load about 12 against our 3) until about 15:04 UTC. The first x4 re-time try was refused at 14:58 (load 9.4, START_LOAD_MAX 2.5); try 2 started at 15:06 (load 2.2). The batch came back at about 15:16 UTC, larger: about 33 CPUs' worth (35 running threads at 15:24), package 0 at 100 °C and throttling, during the ours x4 re-time's np 1 repeats. Package 0 went to 98–99 °C, and its throttle count rose by about
  16,500 between 13:22 and 13:26. The rate fell about 25-fold after the burst. It hit ours x4 np 16's last repeat and the np 18
  repeats. The service's thread already sat on CPU 32 (the sibling of rank core 12) from about 12:50. The filter and re-times handle it as
  registered; the outcome is under Result.
- **x4 main call (12:30–14:28 UTC): all 12 points RETIME.**
  - ours np 1/2: clock rule.
  - ours np 4/8: siblings 1.00 from about 12:50, before the batch began. The service's thread moved from core 19 (where `h6pin`
    found it at 12:30) onto CPU 32, the sibling of rank core 12.
  - ours np 16/18 and OF at every np: the batch (co-tenant), plus package 0 throttle rises at np 16/18.
  - Peaks over the size: package 0 100 °C, package 1 63 °C. Package 0's throttle count rose by about 191,000 (nearly all after
    13:22); package 1 by 0.
- **x4 re-time 1, ours (15:06–16:18 UTC), under the returned batch:** all 6 points RETIME on co-tenant (np 1–8: siblings
  0.5–4.6, `pkg_rest` 2–10.6; np 16/18: siblings 12–17, `other_on_own` 0.13–0.69, package 0 throttle rises of 2,800–5,100
  per repeat). Checked by hand at 16:19 into `results/h6peek/` on host6, outside the job's folders.
- **x4 re-time 2, ours (19:04–20:00 UTC), quiet node** (the sweep stopped at about 19:01 UTC; others at about 1 CPU or less):
  np 1–16 CLEAN. np 18 RETIME on rule (b) alone: package 0's throttle count rose by 3, 5, 4 and 9 in repeats 1–4, at about
  93–96 °C, with no co-tenant involved. It was the last round, so ours x4 np 18 is FAILED. Peaks: package 0 96 °C,
  package 1 57 °C. Rule (b) counts any rise in a timed run, as registered; it was not reinterpreted after this.
- **x16 main (20:03–21:58 UTC), quiet node** (other users at most 1.3 CPUs): 10 of 12 CLEAN (both codes at np 1–16). The headline
  x16 np 18 is RETIME for both codes on rule (b) alone: package 0's throttle count rose in 3 of 5 ours repeats (6, 11, 10) and
  2 of 5 OF repeats (7, 3) at about 88–93 °C, with every other criterion within limits. Peaks: package 0 93 °C, package 1
  57 °C; package 0's throttle count rose by 37 over the size, all at np 18.
- **x16 re-time 1, ours np 18 (22:00–22:07 UTC), quiet node** (other users at most 1.8 CPUs): a re-time round runs only the
  flagged np, so this was 5 repeats of np 18 back to back, each after a 60 s pre-burn, with no cool-down (COOL_C=0). Package 0
  went from 73 to 99–100 °C within 2 min and its throttle count rose by about 12,800 (about 3,500 per minute), against 3–11 per
  repeat in the main call, where np 18 came after np 16 at 88–93 °C. The re-time's thermal shape, not a co-tenant, is what
  makes the headline fail rule (b) here.
- **x16 re-time 1 verdicts (job's check, 22:18 UTC):** both np 18 RETIME. OF: a throttle rise in all 5 repeats (377–1,737).
  ours: throttle in all 5 (9–1,511), clock in 2, spread 7.4 %.
- **x16 re-time 2 (22:20–22:38 UTC), the last round:** ours np 18 had a throttle rise in all 5 repeats (733–1,381) and spread
  8.8 %; OF np 18 had a throttle rise in all 5 (324–1,599). **The headline x16 np 18 is FAILED for both codes, so the card is NOT
  CLAIMABLE** (addendum 2). The cause is package 0's own heat in np-18-only rounds, not a co-tenant.
- **Job 017, OF x4 re-time 1 (23:02–23:58 UTC; gate passed 23:02:05):** np 2, 4, 8 CLEAN. np 1 RETIME (clock, 1 repeat).
  np 16 RETIME (throttle in 4 of 5, 344–1,321). np 18 RETIME (throttle in 5 of 5; the other user active again from about
  23:56 UTC, up to about 10 CPUs at 23:57, which hit repeats 3–4: siblings 2–3).
- **Job 017, OF x4 re-time 2 (01:04–01:33 UTC; gate passed 01:04:44 after the sweep's return from 23:56 to about 00:47):** np 1
  CLEAN. np 16 had a throttle rise in 4 of 5 repeats (127–740) and np 18 in 5 of 5 (1,522–1,840), so **OF x4 np 16 and 18 are
  FAILED** on rule (b), with no co-tenant (quiet node).
- **Loop quirk:** if a re-time 1 call is refused (no data), that code gets no re-time 2 for the size, because round 2 takes its
  points from round 1's check. Disclose if it happens.
- **Temperatures (stock):** package 1 (ranks 1–8, and rank 17 at np 18) peaked at 67–75 °C; package 0 (ranks 9–16, and rank 18 at np 18: 9 ranks; corrected 16 Dec, it said ranks 9–18) at 93–98 °C at np 16/18, above its
  92 °C `temp1_max` and under TjMax 100 °C. Under addendum 2 there is no temperature stop; only throttle rises count.

- **Job 017 end (01:57:02 UTC 16 Dec):** post control SERIES STAND (+0.49 %; job 013's was +0.75 %). OF x4 np 16 and 18
  FAILED (above). Its np-18 drop (orch 01:42 UTC) was moot: the OF x4 re-times had already run, np 18 included.

**Deviation: the card covers np 1–16 (Aniruddh's decision).** np 18 was excluded by Aniruddh's decision, relayed by orch in a
message stamped 01:42 UTC 16 Dec, after x16 np 18 (both codes) and ours x4 np 18 had FAILED rule (b) on package 0's own heat. The
message's text says "~02:10 UTC". orch's times in the text ran 20–30 min ahead of the coord stamps that night (it calls its 01:40 UTC
message "~02:00 UTC"), so the decision was made at or before 01:42 UTC. **The pre-registration named x16 np 18 as the headline, so this
card's scope was chosen after that failure.** The np 18 data stays in the full records (`final/`), marked FAILED: x16 both codes,
x4 both codes (OF x4 np 18 from job 017's re-time 2). Stock np 18, CLEAN for both codes, is excluded too, as the decision covers
every size. `h6card.py` builds `card/` = `final/` without np 18 and lists the excluded points in each record's `h6_excluded`.
What had been seen: no step time had been read as a table when the decision was made (the agent's first read was at 01:58:10 UTC,
logged). h6check's verdict lines print each point's median, and they were on the agent's screen as each check ran from 11:57 UTC
15 Dec. The agent's 01:41 UTC message told orch so, 33 s before the decision message. None of the agent's messages to orch carried a
step time (checked: they give verdicts, clocks, temperatures, throttle counts).

**Result** (`results/h6-scaling/table-card.txt`, from `card/` and job 017's checks; `table.txt` is the full np 1–18 view).
Time per step, cost = time per step / Δt (Δt ours 0.229784532, OF 0.2, the manifest's), ratio = cost OF / cost ours, efficiency
from np 1 per code:

| size | np | ours ms | OF ms | ratio | eff ours | eff OF | model A [range] | |
|---|---|---|---|---|---|---|---|---|
| stock | 1 | 16.233 | 100.53 | 7.12 | 1.00 | 1.00 | 6.52 [6.4–6.6] | out |
| stock | 2 | 9.613 | 55.88 | 6.68 | 0.84 | 0.90 | 6.69 [6.2–7.1] | in |
| stock | 4 | 6.240 | 34.53 | 6.36 | 0.65 | 0.73 | 6.93 [5.9–8.0] | in |
| stock | 8 | 5.404 | 24.45 | 5.20 | 0.38 | 0.51 | 7.38 [5.9–9.3] | out |
| stock | 16 | 3.956 | 16.59 | 4.82 | 0.26 | 0.38 | 7.38 [5.9–9.3] | out |
| x4 | 1 | 64.658 | 480.58 | 8.54 | 1.00 | 1.00 | 7.95 [7.8–8.1] | out |
| x4 | 2 | 35.995 | 261.79 | 8.36 | 0.90 | 0.92 | 8.36 [7.7–8.9] | in |
| x4 | 4 | 21.449 | 156.56 | 8.39 | 0.75 | 0.77 | 8.92 [7.7–10.3] | in |
| x4 | 8 | 15.247 | 112.90 | 8.51 | 0.53 | 0.53 | 9.88 [8.0–12.4] | in |
| x4 | 16 | 8.647 | 56.16 (FAILED) | [7.46] | 0.47 | [0.53] | 9.87 [8.0–12.4] | – |
| x16 | 1 | 274.939 | 2371.47 | 9.91 | 1.00 | 1.00 | 9.04 [8.8–9.3] | out |
| x16 | 2 | 148.647 | 1305.29 | 10.09 | 0.92 | 0.91 | 9.74 [9.0–10.4] | in |
| x16 | 4 | 89.815 | 804.71 | 10.29 | 0.77 | 0.74 | 10.63 [9.3–12.2] | in |
| x16 | 8 | 67.437 | 657.65 | 11.20 | 0.51 | 0.45 | 12.00 [9.9–14.9] | in |
| x16 | 16 | 34.498 | 281.76 | 9.38 | 0.50 | 0.53 | 11.99 [9.9–14.9] | out (model B 9.56) |

- **score.py on the card** (`results/eval/h6-v9keys-ofhyg/card.txt`, manifest `perf` = `card/`): accuracy, hold-out, refinement
  and perf+replication PASS; "CLAIMABLE [NOT REPLICATED: 1 machine; quote it as single-machine]: measured speedup (headline size) =
  aniruddh-lab-xeon4410t-1: 9.38x" (x16 np 16). **The registered card (headline x16 np 18) is NOT CLAIMABLE** (addendum 1); the
  CLAIMABLE line holds only for the np 1–16 card, with the deviation above.
- **OF x4 np 16 is FAILED** (rule b, job 017's re-time 2) and stays in the card, as addendum 1 says ("score.py scores the data as it
  stands"; a failed point is disclosed). score.py has no per-point verdict input, so its quality column says "ok" for it.
- **score.py's 13 thermal WARNs, checked point by point:** they are per series (pre-burns and np 18 included). Every kept point is
  CLEAN on h6check's rule (b) for its own timed runs, except OF x4 np 16, and every kept point's final spread is ≤ 3.72 %. The
  headline points (x16 np 16) come from the main round, spread 0.23 % (ours) and 0.42 % (OF); the x16 re-time rounds timed np 18 only.
- **Model A** (`predict-s1.txt`): 8 of the 14 clean card points in range. Out: np 1 at every size (above: host6's single core
  costs pimpleFoam more than modelled), stock np 8 and 16 (below: ours' efficiency at the stock grid is 0.38 and 0.26), x16 np 16
  (below; model B's 9.56 was close).
- **Registered probability predictions** (pre-registration items 1–10): 1 headline np 18: not applicable (FAILED, excluded).
  2 x16 np 1 in [8.6, 10.0] and above lab-4's 8.31: hit (9.91). 3 ours x16 np 1 in [250, 300]: hit (274.9); np 18: not applicable.
  4 OF x16 np 1 in [2000, 2500]: hit (2371); np 18: not applicable. 5 t(16)/t(8) in [0.45, 0.65] for both codes at x16: miss (ours
  0.51, OF 0.43). 6 efficiency at np 18: not applicable. 7 spread ≤ 5 % before re-times: miss (main rounds: OF stock np 16 14.4 %,
  OF x4 and ours x4 up to 20.8 % and 45.8 %); after re-times: miss (ours x16 np 18 8.8 %, an excluded point; every card point
  ≤ 3.72 %). 8 a co-tenant re-time needed: hit. 9 controls within ±3 %: hit (+0.75 %, +0.49 %). 10 the card says CLAIMABLE: miss
  for the registered card; the cause was rule (b) on package 0's own heat at np 18, not the spread on a shared node that I
  expected.

**Conclusion:** On one 2-package node, at the scorecard's matched accuracy, ours costs 4.8–11.2× less per unit simulated time than
pimpleFoam over np 1–16 and the three sizes (single machine; np 1–16 by a post-failure decision; OF x4 np 16 FAILED). The ratio grows
with size (stock 4.8–7.1, x4 8.4–8.5, x16 9.4–11.2). At stock it falls with np (7.12 → 4.82) because ours' small grid scales worse than
pimpleFoam on this node. At x16 the two codes' efficiencies at np 16 are close (0.50 and 0.53). The registered headline (x16 np 18)
could not be measured clean: package 0 heats past its throttle point with 9 ranks on it (the layout puts 9 on each package at np 18) in back-to-back rounds, whatever the
co-tenant does.

**Next:** O-018 ledger row and the T-020 report bullet, with the deviation, NOT REPLICATED and OF x4 np 16 FAILED. These host6 records
have no `--mpicount` profile, so they don't feed the large-p projection (score.py section 4). np 16/18 with a cool-down (run B) only if
Aniruddh asks, with a new pre-registration that says these times were seen.

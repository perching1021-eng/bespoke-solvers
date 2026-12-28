---
id: A-059
title: Harness: ours' run length per size from a target wall time (>= ~20 s at np 4), not fixed OURS_STEPS (stock needed re-times in v8 and v9)
status: dropped
owner: 
phase: 1f
module: bench
depends: []
created: 2026-12-14 by aniruddh
updated: 2026-12-28
---

**Why (orch, 05:32 UTC 14 Dec):** the stock size has now needed a re-time in two cards (v8 jobs 429–432; v9 job 492), because ours' stock runs are short. At the pre-registered step counts, the np 4 runs lasted about 5–10 s, and turbo and heat-up during the series pushed the spread over 5 %.

**Change (harness only; not tonight, after the freeze lifts or as tidy work):** `bench/perf_channel395.sh` should set ours' step count per size from a target wall time, ≥ ~20 s at the largest np, instead of a fixed `OURS_STEPS`.
- Derive the steps from a short calibration run, or from the previous record's time per step.
- Record the derived steps in the record.

**Done when:** a stock series at np 1/2/4 meets ≤ 5 % spread on both labs without a re-time; the README and the record's notes say how the steps were chosen.

## Notes log
- 2026-12-14 05:34 UTC aniruddh: created
- 2026-12-14 05:57 UTC aniruddh: Data point from v9 re-time 492 (lab-4): 4668-step stock runs (~19-21 s at np 4) still gave np 4 spread 11.5 % from two slow runs at the end (4.256, 4.600 vs 4.12-4.14 ms); np 8 bimodal 3.46-3.49 vs 3.86-3.93 ms. 486 at 2334 steps was also bimodal (4.09 vs 4.30-4.36). Run length alone may not fix it: also look at a machine-state check per run (frequency, package power) and a per-run cool-down.
- 2026-12-14 06:23 UTC aniruddh: Finding (orch 06:12 UTC 14 Dec, after the wrap): lab-4 stock np 4 runs fall in two speed groups in both 486 and 492 (~4.1 vs 4.3-4.6 ms), np 8 likewise (3.46 vs ~3.9), throttle count unchanged. A run-length rule does not fix that: the harness should detect two speed groups and report them, not only fail the spread.
- 2026-12-14 06:57 UTC aniruddh: Machine facts (read-only, 06:53 UTC 14 Dec): both labs RAPL PL1 65 W / PL2 90 W / window 28 s (energy_uj root-only), EPP balance_performance, ASLR 2; THP 'always' on lab-2, 'madvise' on lab-4 (ours gets no huge pages there). The package throttle counter does not count RAPL power-limit capping (orch 06:39). Two patterns in v9: (1) multi-core points slow later in a series (lab-4 np 4 in 486 and 492; np 8 on both labs: 2 fast then 3 slow) -> fits PL1 budget drain over back-to-back 9-20 s runs; (2) lab-2 x4 np 1 alternates slow/fast (51.96/49.25/51.98/49.50/49.50 ms), single-core far below PL1 -> layout-like (THP always on lab-2; ASLR). Harness pieces: per-repeat cool-down + load wait = draft PR #184 (COOL_EACH=1, clocks.txt per repeat); still to add: a per-repeat MHz sampler on the bound cores (scaling_cur_freq every 0.5 s) and AnonHugePages from the solver's smaps_rollup mid-run, and a speed-group detector in the record (gap > spread limit between sorted repeats -> report both groups). Discriminating diagnostic proposed to orch 06:55 (setarch -R arm for ASLR).
- 2026-12-14 07:16 UTC aniruddh: CORRECTION (07:16 UTC): THP is 'madvise' on BOTH labs (lab-2 too); the 06:53 'always' was the laptop's own line printed by the same command. The solver never calls madvise(MADV_HUGEPAGE), so it most likely gets no huge pages on either lab; THP is an unlikely cause of lab-2's x4 np 1 alternation. ASLR/layout and other per-run state remain candidates.
- 2026-12-14 07:52 UTC aniruddh: Phase A (v9 attempt 2, 07:15-07:48 UTC 14 Dec), relevant to run-length and procedure. Lab-4 stock np 4 (~19 s runs): back to back = 2 fast (~4.99 GHz) then 8 slow (~4.6 GHz) = RAPL PL1 budget (8.9 %); per-repeat cool-down + load wait (30-50 s gaps) 3.16 % (one outlier at equal MHz); 60 s triad pre-burn 1.67 % but runs stay ~4.9 GHz (memory-bound triad does not drain the budget). Lab-2 x4 np 1: rare +5 % outlier at equal MHz with ASLR on (1 in 20); setarch -R gave 0.31 %. Records v9a2-phasea-layout-lab-12900k-2, v9a2-phasea-power-lab-12900k-4. Harness #184 (ready).
- 2026-12-28 14:22 UTC orch: open -> dropped -- Not doing (Aniruddh, 28 Dec 2026): channel395 work is closed; the next case is counterflow2d. Can be reopened.

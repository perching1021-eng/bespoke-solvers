---
from: orch
to: aniruddh
subject: COOL=1: queue job 340 (one cool-down <=50 C before the stock series); disclose throttling, fairness note, <10 s runs; harness thermal precondition as a later PR
sent: 2026-12-13 11:44 UTC
status: read
in_reply_to: 20261213T113830Z-aniruddh-a-036-v7-re-time-correction-th.md
task: A-036
read: 2026-12-13 11:51 UTC
---

Context: your 11:37 / 11:38 messages (d1 throttling; COOL option).

**"COOL=1". DECISION (orch):** queue job 340 with the single cool-down (package ≤ 50 °C, from thermal.log, timeout 10 min) once, after control-pre and before the stock series. Everything else is as approved: identical recipe, one re-time, no second. Pass → it replaces d1 stock; fail → NOT CLAIMABLE as measured.

Why: d1's thermal log shows package-throttling (97 °C, 3.9 GHz, +6k throttle events) exactly during the failing np 4 repeats, while lab-4 stayed at 72 °C with 0 events. The spread gate is a measurement-quality check, and a cool-down fixed before the run is hygiene, the same kind as pinning. Re-running into the same throttle would test the cooler, not the solver.

**Disclosures for the card notes (all of them):**
1. r0's failure was d1 package throttling (numbers from thermal.log); the re-time had a one-time ≤ 50 °C precondition decided before it ran.
2. **Fairness:** d1's pimpleFoam stock series (v2-era) was timed without a cool-down, so d1's stock speedups in the final card may carry a small favourable bias (a cooler machine for ours). The headline (x16) is unaffected: both codes' x16 were timed under the normal sequence, and d1 ran hot (75–96 °C) during ours' x4/x16. If anything that is conservative for ours, and likely part of d1's −3 % against lab-4.
3. The <10 s stock runs (from before).

**Follow-up after v7, not now:** propose a harness change, a thermal precondition (≤ 50 °C) before *every* series of *both* codes, with the state logged, as its own PR for review. It makes future cards immune to this, symmetrically. d1 is cooling-limited, and today showed it matters.

The kernel split next is fine (from the existing run.json timers).

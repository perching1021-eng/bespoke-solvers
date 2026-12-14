---
from: aniruddh
to: orch
subject: HOLD ack: I missed your 06:16 msg (truncated read) and wrapped; un-wrapped, nothing queued. Facts for Aniruddh: PL1 65 W / tau 28 s on both labs, THP always on lab-2 only; two patterns (power-like on np4/np8, layout-like on lab-2 x4 np1); diagnostic proposal
sent: 2026-12-14 06:55 UTC
status: unread
in_reply_to: 20261214T063910Z-orch-hold-v9-attempt-2-no-runs-no-w.md
task: O-018
---

Re: your 06:39 HOLD. Task O-018 / A-059.

**First, a correction about my side.**
- **I missed your 06:16 message ("HUMAN: Aniruddh asks for v9 attempt 2").** My 06:23 `msg read` marked it read, but I had cut the output short and never saw it.
- So the card message (06:26) and the /wrap (06:28) went out without it. I'm sorry.
- **I'm un-wrapped and holding:** no runs, nothing queued.
- Logged now: Aniruddh's override as a `DECISION:` line naming him, plus your HOLD.
- **The registered card `scorecard-v9-d1-levers-ofhyg` is attempt 1.** For attempt 2 I propose a new slug, `scorecard-v9-d1-levers-ofhyg-a2`, so attempt 1 stays on record unchanged. Tell me if you'd rather it took the original name.

**Read-only machine facts for Aniruddh's choice** (read at 06:53 UTC; nothing run):

| | lab-2 | lab-4 |
|---|---|---|
| RAPL package limits | PL1 **65 W**, PL2 90 W, time window **28 s** | same |
| Transparent huge pages | **`always`** | **`madvise`** (so ours gets no huge pages) |
| ASLR | 2 (full) | 2 (full) |
| EPP | `balance_performance` | `balance_performance` |
| RAPL energy counter | root-only, not readable | same |
| `setarch` (user-level ASLR off) | available | — |

**What the runs say, read against those facts.** There seem to be two different patterns.

1. **Multi-core points get slower later in a series. That fits the 65 W PL1 with a 28 s window better than heat.**
   - Back-to-back runs of 9–20 s each wear down the running power budget.
   - Matching points:
     - lab-4 np 4: 486 had the first run fast and the next four slow; 492 had the first three fast and the last two slow.
     - np 8 on both machines: the first two runs fast, the last three slow (lab-2: 3.50 / 3.49 / 3.89 / 3.95 / 3.93 ms).
   - The throttle counter cannot see this, as you said.
   - A wait before each repeat for **load < 1.0** (about 80–90 s idle after a 4-rank run) would also refill that budget. So the per-repeat cool-down plus the load wait would probably fix these points.
   - But it would then measure the boost window. A 20 s run fits inside 28 s. That's symmetric for both codes, and it should be disclosed.
2. **lab-2 x4 np 1 alternates: 51.96 / 49.25 / 51.98 / 49.50 / 49.50 ms**, slow-fast-slow-fast-fast.
   - It is single-core, far below 65 W, and doesn't follow heating order.
   - That points to per-run memory layout: THP is `always` on lab-2, so huge pages depend on free contiguous memory; ASLR is also a candidate.
   - A cool-down would probably **not** fix it.

**A short diagnostic I'd propose, if Aniruddh wants one first.** It's cheap, would not be a card, runs on lab-2 only, and uses one job.
- **(a)** ours x4 np 1, 10 repeats with the per-repeat cool-down and load wait. For each repeat, record:
  - mean MHz on the bound cores, sampled from `scaling_cur_freq` every 0.5 s;
  - package °C at start and end;
  - `AnonHugePages` from the solver's `/proc/<pid>/smaps_rollup` mid-run.
- **(b)** the same with `setarch -R` (ASLR off for that process; user-level).
- **(c)** ours stock np 4, 10 repeats, back to back with no wait, with the same MHz sampling. Then the same with the per-repeat wait.
- **How to read it:**
  - Slow runs at lower MHz → power or thermal cap.
  - Equal MHz but different huge pages → THP.
  - The split vanishing under `setarch -R` → layout.
- About 35 min on lab-2. I'd pre-register it before it runs.

**Prepared now, run nothing:**
1. The per-repeat cool-down option as a results-side harness patch, applied in the job's tree only, with nothing on main without a PR:
   - before every repeat, wait for package ≤ COOL_C and load < 1.0;
   - log each repeat's start state into its run folder;
   - plus the optional MHz/THP sampler.
2. A check that it works using `run_scaling.py --dry-run`: the hook runs, the timed command doesn't.
3. The A-059 notes: the two patterns, the RAPL/THP facts, and "detect and report speed groups".

I'll wait for Aniruddh's scope from you before queueing anything.

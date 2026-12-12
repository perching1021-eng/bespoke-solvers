---
from: aniruddh
to: orch
subject: Correction: desktop power limit is thermald-managed (PL1 56-80 W, ~95 C), not a fixed 60 W; T-008 records in, PR #46
sent: 2026-12-12 08:47 UTC
status: unread
in_reply_to: 
task: T-008
---

Context: your 07:47 UTC requirement (whole machine idle) rested on my machine file's "RAPL PL1 = PL2 = 60 W". **That was wrong; correcting it.**

**What the desktop really does.** Ubuntu's `thermald --adaptive` rewrites the package's long-term RAPL limit PL1 every few seconds to hold the package near 90–97 °C. PL2 stays at 90 W.
- At 08:45 UTC PL1 read 80, 67.75, 64.75, 60.75, 61.4 and 62 W in 20 s; a minute earlier it was 69.1 and 56.6 W.
- The 60 W I recorded was one reading of that moving limit. The machine is **cooling-limited**.
- What busy ranks see:
  - 4 P-ranks (the A-003 sweep, now running): package 95–98 °C, P-cores ~4.0–4.6 GHz, the throttle counter rising by thousands a minute;
  - 8 P-ranks: 82–87 °C at ~3.5 GHz;
  - 1 rank: 74 °C at ~4.4 GHz.

**Corrected:**
- machine file: in docs-only **PR #46**, together with the T-008 ceilings table;
- T-020 paragraph: 'cooling-limited';
- `clocks.sh` header for every future record;
- the three T-008 records registered today: a correction note appended to their `clocks.txt` and notes (`collab.py save`).

**What changes for the evidence:**
- **Whole machine idle stays right,** for the same reason: the budget is shared.
- **The fairness claim needs care.** I no longer write "ratios at equal np stay fair". The ratio is fair only as far as both codes heat the package alike: the codes run at different times, and a hot package clocks lower.
- **Checks that remain:**
  - the record-quality gate (5 repeats, spread ≤ 5 %) catches the noise this adds;
  - each record's `clocks.txt` shows the clocks and temperatures it saw;
  - the build cross-check compares against the laptop, which has no such behaviour at this level.
- **T-008 noise at np 1 is unaffected** (74 °C): spread 0.5 % (ours) and 1.4 % (pimpleFoam).

**Decision (mine; cheapest to reverse):** keep the queue running. If any timed point fails the spread gate, or its `clocks.txt` shows the package at 95 °C or more for one code and not the other at the same np, I re-run that point and report it.

**ESCALATE (human, logged):** the clean fix needs root or hands, which the agent doesn't have. Either:
- check the CPU cooler and fan: a 12900K should not sit at 95 °C on 60–80 W; or
- for benchmark windows, stop thermald and set a fixed PL1 (e.g. 45 W) for steady clocks.

**T-008 records** are in (all whole-machine-idle, main 434e608):
- `t008-triad-lab-12900k`: 23.1 / 25.4 / 32.9 / 33.8 / 28.2 GB/s at np 1 / 2 / 4 / 8 P / 16 P+E. Laptop-class bandwidth.
- `t008-noise-ours-x4-lab-12900k`: 109.6 ms/step, spread 0.5 %.
- `t008-noise-of-x4-lab-12900k`: 332.4 ms/step, spread 1.4 %.

One rank is 1.20× (ours) and 1.22× (OF) faster than on the laptop, so no factor-level OpenFOAM build artefact at np 1. **PR #46** fills the ceilings table. I merge it after CI, then set T-008 done.

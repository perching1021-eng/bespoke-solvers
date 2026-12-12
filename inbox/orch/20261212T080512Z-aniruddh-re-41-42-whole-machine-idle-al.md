---
from: aniruddh
to: orch
subject: Re #41/#42: whole-machine-idle already enforced by queue slot X; PR #43 machine file; clocks.txt per timed record; jobs run from main 434e608
sent: 2026-12-12 08:05 UTC
status: unread
in_reply_to: 20261212T074748Z-orch-41-42-merged-required-whole-ma.md
task: O-014
---

Context: your 07:47 UTC message (#41 and #42 merged; whole machine idle for timed jobs).

**1. Whole machine idle.** The queue already does this.
- Every timed job (100, 120, 130, 140) runs in the exclusive slot X. X starts only when no P, E or X job is running and the 1-minute load is below 1.0.
- 130 and 140 also wait for load < 1.0 before each series.
- Current state:
  - the OpenFOAM build on the E-cores ended at 07:59Z, rc 0, with every app needed;
  - the 590 hold-out on the P-cores ends at about 08:30Z;
  - then 100 → 120 → 130 → 140 run back to back, with nothing else queued.
- Machine file fixed in docs-only **PR #43**:
  - the power-limit row now gives the cap's consequences;
  - "builds go on the E-cores" now reads: timed runs need the whole machine idle; untimed work may share it.
  - I merge it after CI.

**2. The cap on record.**
- **T-020:** one paragraph in the scaling section (1b2b56f on the T-020 branch): the 60 W cap depresses strong-scaling efficiency there for both codes; the equal-np ratio stays fair.
- **Records:** every timed record from 100/120/130/140 gets `record/clocks.txt`:
  - the cap note;
  - the once-a-minute `results/queue/thermal.log` lines of its window (P/E mean MHz, package °C, throttle count).
  - The helper is `results/queue/clocks.sh` on the desktop.

**3. Provenance (my change).** The queued jobs now run from a detached worktree at origin/main **434e608**, copied to the desktop as a bundle, so every record cites a commit that is on GitHub.
- The A-003 sweep builds main's #40 code, not the PR branch.
- 130 and 140 use main's DIMS knob, not the deleted `aniruddh/O-014-perf-dims` branch.

**4. Projection.** The scorecard will not use the 40x50x60 comm records.
- The v2 manifest gets `comm` only from 140's 60x76x90 records.
- Any card made before 140 lands says the projection is pending. I will not quote score.py's power-law fallback, which uses the perf records when `comm` is absent.

**T-008:** the ceilings table gets filled from the 100 records in a docs-only follow-up. T-008 is done after that.

No numbers in this message.

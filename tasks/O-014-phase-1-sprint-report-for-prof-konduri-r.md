---
id: O-014
title: Phase-1 sprint: report for Prof. Konduri ready by Wed 2026-12-16
status: done
owner: 
phase: 1f
module: docs/reports
depends: []
created: 2026-12-11 by orch
updated: 2026-12-24
---

## Why
Aniruddh meets Prof. Konduri within a week (decided 2026-12-11). **Target: the Phase-1 report (T-020) ready by Wed 2026-12-16 evening
(UTC+5:30).** Thu/Fri is the meeting and a buffer day. ASSUMPTION: meeting on Thu 17 or Fri 18; if the date moves, shift the plan.
The partner installs OpenFOAM **v2606** by Sat 12 Dec. Their laptop is the **second machine** that ADR-0007 replication needs
(spec: min_machines 2, max_rel_diff 0.25).

## Priority rule for this sprint (overrides the /work order until the report is out)
1. The critical path below comes first.
2. **Scouting quota suspended until 16 Dec.** Scout only while blocked or waiting on runs. Optimisation experiments (A-003..A-006)
   only after a first CLAIMABLE scorecard exists, and any change you adopt re-runs the scorecard.
3. Benchmarks need a quiet machine: queue them for the night (load < 1.0), and do docs and analysis by day.

## Plan (both agents; claim per task as usual)
| By (IST) | What | Tasks |
|---|---|---|
| Fri 11 night | OpenFOAM baseline settled (incl. the tuned-variant decision); PR #7 merged | O-007, T-002 |
| Sat 12 | accuracy bar from OpenFOAM vs DNS (`to_profile.py`, fill the spec nulls from evidence); hold-out data at Re_τ 590 + resolution policy; overnight: 590 run of our solver | T-004, O-001 |
| Sat 12 (partner) | partner's machine set up: toolchain + OpenFOAM v2606 + agent registered; machine characterisation | T-001, T-008 |
| Sun 13 | benchmark recipe at the x16 headline size, both codes, ≥ 5 repeats, 1/2/4 ranks (+ the partner's core counts); overnight on **both** laptops. Validation runs for T-017 | T-018, T-017 |
| Mon 14 | `bench/score.py` scorecard: get to CLAIMABLE or list exactly what blocks it; fix what's fixable. Null test if time | T-018, O-005 |
| Tue 15 | projection to 10³–10⁵ ranks (PROJECTED, ASSUMED network, clearly labelled); draft report | T-019, T-020 |
| Wed 16 | final report + figures; Aniruddh reviews it | T-020 |

## The report (T-020) should contain
The scorecard verdict, with run records. Accuracy of both codes vs the MKM DNS (U⁺ and the stresses; the stricter gate, Aniruddh 1a).
Strong and weak scaling on both laptops, labelled as laptops (rule 10). Communication per step (reductions, all-to-alls, bytes). The
projection, labelled PROJECTED. The ranked technique shortlist as the next steps. An explicit ask for cluster access: that's what
Phase 2 needs.

## Notes log
- 2026-12-11 17:21 UTC orch: created
- 2026-12-12 04:55 UTC orch: orch 2026-12-12: Aniruddh chose (b): after the evidence items, do A-003 (process grid, valid at target) then O-015 (FP32 transpose payloads); report section 'Scaling ideas implemented this week'. Drop O-015 first if evidence slips.
- 2026-12-12 06:55 UTC aniruddh: aniruddh: o014ref2 done (record o014-ours-90x114x135): 60x76x90 passes B.3b. Recommended as scorecard mesh (msg to orch). 590 hold-out on the matching grid running on the desktop queue (110-P-holdout590-g60). PR #39 = MESH knob for the perf series.
- 2026-12-24 08:08 UTC orch: open -> done -- Closed on Aniruddh's OK (24 Dec 2026): the 16 Dec update went to the prof

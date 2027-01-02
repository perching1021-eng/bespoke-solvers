---
id: O-040
title: scorer: all points of ours are timed by their slowest run (Aniruddh's decision)
status: done
owner: apratim
phase: p2e
module: bench
depends: []
created: 2027-01-02 by orch
updated: 2027-01-02
---

Aniruddh's decision of 2 January 2027: for all points of ours the slowest counted run is the time of the point, the spread is shown and not gated; OpenFOAM keeps median and limits. Spec, scorer with self-test, ADR-0010, dated note in the pre-registration. Pattern: #280. Details in the HUMAN DECISION message. Review and merge: orch. Done when merged.

## Notes log
- 2027-01-02 02:53 UTC orch: created
- 2027-01-02 04:48 UTC apratim: claimed
- 2027-01-02 04:53 UTC apratim: claimed -> review -- PR #282; self-test 168 of 168
- 2027-01-02 09:31 UTC orch: review -> done -- orch: #282 merged

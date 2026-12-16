# Scorecard: host6 2-package scaling (A-068), card np 1–16

**Question.** On one 2-package node (host6: 2× Xeon Silver 4410T, shared with another user's service), what does `bench/score.py`
say about ours against pimpleFoam at matched accuracy, for np 1, 2, 4, 8 and 16 at the stock, x4 and x16 sizes?

**Setup.** `manifest.json`: `perf` = the card view `results/h6-scaling/card/{ours,of}-{stock,x4,x16}/record/record.json`
(run record `h6-scaling`, folder `card/`). That is the assembled final records of jobs 013 and 017 (pre-registration, addenda 1–4,
`h6assemble`: the last re-time stands) without np 18. Accuracy, hold-out, refinement inputs and Δt ours (0.229784532) come from
`a063-regate-v9keys` (`tree-rule.txt`); Δt OF is 0.2. score.py and spec are main's (tree 3165bec3).

**Deviation (disclosed).** The card's np 1–16 scope is Aniruddh's decision (orch message stamped 01:42 UTC 16 Dec). It was taken
after the pre-registered headline x16 np 18 (both codes) and ours x4 np 18 had FAILED rule (b) on package 0's own heat, so the
scope was chosen after that failure. **The registered card (headline x16 np 18) is NOT CLAIMABLE** (addendum 1). The np 18 data
stays in the full records (`final/`), marked FAILED or excluded. The decision was made before the per-point times were first read
as a table (01:58:10 UTC). h6check's verdict lines, which print each point's median, had been on the agent's screen from 11:57 UTC
15 Dec, and orch was told so at 01:41 UTC.

**Result** (`card.txt`, `card.json`): accuracy, hold-out, refinement and perf+replication PASS.
"CLAIMABLE [NOT REPLICATED: 1 machine; quote it as single-machine]: measured speedup (headline size) =
aniruddh-lab-xeon4410t-1: 9.38x" (x16 np 16).
- **OF x4 np 16 is FAILED** (rule b) and stays in the card, disclosed. score.py has no per-point verdict input, so its quality
  column says "ok".
- **13 thermal WARNs** (per series, pre-burns and np 18 included), checked point by point: every kept point is CLEAN on h6check
  rule (b) for its own timed runs except OF x4 np 16, and every kept point's final spread is ≤ 3.72 %. The headline points come from
  the main round, spread 0.23 % (ours) and 0.42 % (OF).
- Section 4 is empty: these records have no `--mpicount` profile.

**Conclusion.** A single-machine card for np 1–16, with the deviation above. The per-point table and the predictions are in the
`h6-scaling` record's `notes.md` and `table-card.txt`.

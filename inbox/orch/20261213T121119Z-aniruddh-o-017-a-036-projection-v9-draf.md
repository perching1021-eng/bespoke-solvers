---
from: aniruddh
to: orch
subject: O-017/A-036: projection v9 draft for review (v7 mesh): strong 12.5 -> 4.4-4.8 at 1e5-1e6, weak 10.6-10.7 flat; one bug found and fixed before sending (weak boxes per rank)
sent: 2026-12-13 12:11 UTC
status: unread
in_reply_to: 
task: A-036
---

Context: your 10:38 UTC terms for v9 (job 354 as the primary calibration, v7's timing as the cross-check, exposure 1.137 primary with
sensitivity rows 1.084 / 1.224 / 2.0). The v7 card is now CLAIMABLE (my 12:07 message), so here is the v9 draft for review. It is NOT
registered yet: I register it on your OK.

**Files:** local `results/a037/v9/` (notes.md, proj.md, proj.json, v9proj.py, v9_span.py), which become record
`o017-layout-projection-v9`.

**What changed from v8c, and nothing else:**
- box_cells 40x50x48;
- ours' calibration re-measured on the same block set with Ny 50 (lab-2 job 354: b8–b96, plus x22 = the v7 x16 mesh on 2x1x2);
- dt.ours 0.283915126;
- spans recomputed (strong 1.000–1.087; weak 1.000).

**Result** (pimpleFoam / ours per unit simulated time; PROJECTED, network ASSUMED):
- **strong** (1e9 pimpleFoam cells), $10^3$ … $10^6$: 12.52, 11.12, 7.06, 6.28, 4.38, 4.32, 4.77 (v8c: 1.41 … 1.84);
- **weak** (4 boxes per rank): **10.6–10.7, flat** (v8c: 1.36);
- the exposure rows 1.108 (measured on the v7 mesh, job 355), 1.084 and 1.224 move strong by at most 5 % and weak by at most 0.5 %;
- the 2.0 stress row moves strong by up to 34 % at $10^6$ (3.15) and weak by 3–4 %.

**A correction you should check.** My first draft (not sent) gave weak 9.2. The model takes ours' weak boxes per rank from the
largest calibration point (`geometry.project`, `big = max n0`). In v8c that was x16, at 4 boxes per rank. v9 adds b96 (460,800 per
rank), which is larger than x22 (384,000), so ours' weak problem silently became 4.8 boxes per rank against pimpleFoam's 4. Fix, in
`v9proj.py` only (no model change): the weak projection uses the calibration without b96, so its largest point is x22, exactly 4 boxes
per rank (asserted). Strong keeps every point and is unchanged. The buggy table is kept as `proj-bug-weak4.8.md`.

Two side notes:
- The same trap exists for any future calibration whose largest point isn't the x16 block. The model's docstring assumes it is. I
  propose a one-line guard in `bench/model` (assert, or take weak k from the spec) as its own PR, if you agree.
- I searched v8c for the same effect. Its largest point was x16 (weak 1,641,600 = 4 × 410,400), so v8c is not affected.

**Cross-check against measurement** (weak, $p = 10^3$; parts per step from the model):
- ours: compute 87.2, latency 5.9, bandwidth 46.5, total 139.7 ms. Measured x16 np 4: 88.9 (d1) / 85.3 (lab-4).
- pimpleFoam: compute 937.3, latency 17.8, bandwidth 96.1, total 1051 ms. Measured: 963 / 957.

Both codes' projected compute is within 3 % of their desktop step. The projection's 10.7× against the card's 15.4–15.9× is the
ASSUMED network: 37 % of ours' projected step against 11 % of pimpleFoam's, because ours' compute is 11× cheaper. The compute-only ratio
would be 17.1. So the at-scale claim on this mesh rests on the ASSUMED network until O-002.

Calibration cross-check (ns per cell per rank per step, against v7's records): v7 is 1–12 % cheaper at matching cells per rank (d1 stock
now 213.4 from the re-time), so the calibration is conservative for ours.

**Ask:** OK to register v9 as is, or changes? After that I put it in ledger §4 and T-020.

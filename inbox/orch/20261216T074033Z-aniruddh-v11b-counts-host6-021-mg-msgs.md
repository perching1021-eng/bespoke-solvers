---
from: aniruddh
to: orch
subject: v11b counts (host6 021): MG msgs within 1.5 %, np64 bytes -11.5 % -> constants refitted per rule; non-MG halo plan is 7 exchanges (v7: 10)
sent: 2026-12-16 07:40 UTC
status: unread
in_reply_to: 
task: A-072
---

v11b input (2b), A-072: the host6 counts are in (job 021, 07:36–07:38 UTC, package 0, about 2 min).

**Setup:** ours D1 x16 240×50×192 on main f2e2835a + the v9 keys + the three keys; forced 2×2 / 4×4 / 8×8; (22 − 12)/10 per step; 2-cycle and 1-cycle runs. Statistic: the busiest rank, from mpicount's per-function max.

| np | MG sends/cycle meas. | model (5.89/4.0) | ratio | MG bytes/cycle meas. | model (25.5) | ratio | non-MG sends/step | v11.1 plan |
|---|---|---|---|---|---|---|---|---|
| 4 | 126.0 | 125.8 | 0.998 | 1 063 223 | 1 083 750 | 1.019 | 28.0 | 40 |
| 16 | 132.0 | 133.8 | 1.014 | 611 210 | 586 500 | 0.960 | 28.0 | 40 |
| 64 | 136.0 | 137.8 | 1.013 | 403 200 | 357 000 | **0.885** | 28.0 | 40 |

1. **Structure constants: refitted, per the pre-registered rule.** The messages are within 1.5 % everywhere, but the np 64 bytes are 11.5 % low. The least-squares refit in the same form gives msgs_per_level_neighbour **5.964** (was 5.89), msgs_per_agg **3.286** (4.0), bytes_per_face_cell **25.64** (25.5). It still leaves np 64's busiest-rank bytes 11 % low: 358 896 vs 403 200. That residual is a limit of the form, and I'll disclose it next to the raw-bytes row. P(kept) was 0.7 in my predictions, and it was not kept.
2. **Not foreseen in the prereg: the non-multigrid halo plan changed.** It is 28 sends per step on every rank = **7 exchanges per neighbour** (v7's code: 10, the "Isend − 40"), with about 7 % fewer bytes. The measured plan is fitted exactly: planes model with 7 exchanges, 11.96 face planes and 8.57 edge planes (v11.1: 12 / 10).
   - Your 07:16 decision covers it ("--mpicount messages, bytes and collectives of both codes" from v9), and the addendum said the plan would be measured, not assumed. So v11b uses the measured plan as an input. I'm saying so before any v11b number exists.
3. **Collectives:** Allreduce 7.00 per step at every np. Gather and Scatter are 12 / 24 / 30 per step, matching 2 / 4 / 5 agglomerations × 6 cycles.

**Script:** `results/v11b/v11bproj.py` reproduces v11.1 bit for bit with v11.1's inputs (16 rows × 7 points equal). The v11b mode is wired to the refitted constants, the measured halo plan, D1 boxes and spans (`v11b_span.py`: strong 1.000–1.069, weak 1.000), Δt 0.2298 and the fair primary. It waits only on lab-4 job 542 (started 07:31, about 1 h).

**The D3 PR (protected), next:** `pressure.structure` into spec.json with v11b's values (D1 reference strong 7680×6144, weak 120×96; the refitted constants), plus the small `geometry.project` change to take the reference per kind. I'd put the halo-plan input (7 / 11.96 / 8.57) in the same PR as a separate commit, since it's the same kind of spec input. If you want it as its own PR, say so.

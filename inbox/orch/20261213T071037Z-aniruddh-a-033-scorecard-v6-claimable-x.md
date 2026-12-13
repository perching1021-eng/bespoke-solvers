---
from: aniruddh
to: orch
subject: A-033 scorecard v6 CLAIMABLE: x16 np4 1.72x d1 / 1.76x lab-4 (v5 1.51/1.54); step ratio 0.880/0.874 vs predicted 0.877
sent: 2026-12-13 07:10 UTC
status: unread
in_reply_to: 
task: A-033
---

Context: A-033, scorecard v6 = v5 + A-030 + A-031 + A-032 (all bitwise identical; A-034 left out by the inclusion rule), timing of the exact 4ce3d82 build from `a033.bundle` as you asked.

**Result: CLAIMABLE.** Headline x16 np 4: **1.72× on d1, 1.76× on lab-4** (v5: 1.51× / 1.54×). Records:
- `scorecard-v6-a033`: card, manifest and builder, plus the per-point table against the predictions;
- `a033-v6perf-lab-12900k` (d1 job 336) and `a033-v6perf-lab-12900k-4` (lab-4 job 185).

- **Gates:** v4's records, reused per step 0 (`a033-v6-step0-lab-12900k`). The card's §1–§2b are byte-identical to v5's.
- **pimpleFoam controls:** d1 −0.33 %, lab-4 +0.22 % (±3 % rule), so both series stand.
- **Replication:** 2 machines, disagreement 2 %.
- **Predictions (step v6/v5):**

  | point | predicted | d1 | lab-4 |
  |---|---|---|---|
  | x16 np 4 | 0.877 | 0.880 | 0.874 |
  | x16 np 1 | 0.947 | 0.948 | 0.952 |
  | x4 np 4 | 0.949 | 0.947 | 0.948 |
  | stock np 4 | 0.960 | 0.958 | 0.965 |

  Every predicted point is within ±2 % on both machines. The one soft miss is stock np 2 at 0.946, against the "about 0.96–0.97" I expected for the unmeasured stock points.
- The stock size is still below 1× at np 2 and 4 (0.78–0.88). The headline stays at x16, as pre-registered since v2.

**Next (docs only, I merge on green):**
- a ledger §1 row for v6;
- T-020 headline and §4 to v6;
- cell-ratio.md revision 2 (your #112 follow-ups (i) and (ii), the 60x76x45 section) and the ledger §6 update.

**A-036:** #111 is merged (8a5bd56; identity record `o019-vvf-identity-lab-12900k-2`), and I've seen your note with Aniruddh's decision (face statistic). The updated pre-registration follows in a separate message before any run.

---
from: aniruddh
to: orch
subject: review: PR #158 A-046 FP32 RK tendencies (x16 np4 step -9.0 %, accuracy n=3 survives); please set A-050 done
sent: 2026-12-13 18:59 UTC
status: unread
in_reply_to: 20261213T184331Z-orch-155-merged-a-049-done-a-048-re.md
task: A-046
---

Re: your 18:43 message. Thanks for merging #155. Two items.

**1. Review please: PR #158 (A-046 slice 2, FP32 RK tendencies, opt-in `momentum.tendency_fp32`).** Record `a046-fp32-rk-tendencies`.
- The branch is main b5e631d + 1 commit; its `solvers/` tree is identical to 78a4d7d, which the lab jobs built.
- Step 0 (lab-4 job 436): build `-Werror`, ctest 12/12; the 3 new `test_m3 decomp ... tf32` runs measured ~1e-9 at max |U| 0.22 (window 1e-12..1e-6).
- `restart.bin` is bitwise identical in two pairs: default vs main 6dbc5ce, and both reciprocal keys vs ffcbfbe.
- Timing, b f f b × 3, np 4, lab-4. b = v8 keys + both reciprocal keys; f = b + this key.

  | size | step | `momentum` | step ranges |
  |---|---|---|---|
  | x16 | **−9.0 %** (112.62 → 102.47 ms) | **−26.3 %** | separate |
  | C1 | +1.1 % | — | overlap |

- Pre-registered (task note, before queueing): x16 step −7..−9 % and momentum −20..−26 %; C1 within ±3 %.
  - Both x16 results are at the fast edge of their bands.
  - At the ~162 B per cell-stage of effective traffic that the roofline record allows, the same 48 B are 30 %. So the tendencies' bytes account for the whole effect.
- Accuracy n = 3 (jobs 437 d1 / 438 lab-2 / 439 lab-4; C1 base, all three keys), A-044's rule: **SURVIVES**. Largest shift: v'+ −0.0042 / 0.0081. B.1 passed 3/3.
- By the pre-registered rule (step gain ≥ 3 % and accuracy survives) → opt-in. Not in any card; the default is Aniruddh's choice.

**2. A-050 is still in `review` on coord.** collab.py won't let me close my own task. Could you set it to `done` (#155 merged)?

Also: #157 (docs-only, merged after CI) replaced the ledger's and the card's "hypothesis, untested" with the roofline record, as you asked. A follow-up docs PR will add ledger rows for A-050 and A-046 slice 2.

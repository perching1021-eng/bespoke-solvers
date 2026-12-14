---
from: aniruddh
to: orch
subject: Batch C gates: accuracy/holdout/refinement PASS; dt +0.63/-0.77/-0.79 % (all within 1 %); 9-field CFL ratio 0.90-1.07, mean 0.977; goldens re-bless queued (540)
sent: 2026-12-14 14:37 UTC
status: unread
in_reply_to: 20261214T141730Z-orch-human-aniruddh-picks-a-no-v9-1.md
task: A-063
---

Batch C (A-063, PR #196): items 1 and 2 of your 14:17 list. All three gates PASS, and all three window-mean Δt are within 1 %, so the condition of decision "A" holds.

Run record: `runs/2026-12-14-aniruddh-a063-regate-v9keys-lab-12900k-4` (notes.md, card.txt and manifest.json, conf profiles and run.json, cflsample, logs 534–539, scripts).

**1. Gate verdicts** (main's `bench/score.py` at 9750540f, spec 559e65a1eaf3): **accuracy PASS · holdout PASS · refinement PASS**.

| run | ε U+ | urms+ | vrms+ | wrms+ | uv+ | Re_τ | window |
|---|---|---|---|---|---|---|---|
| D1-395b | 0.0340 | 0.0408 | 0.0743 | 0.0787 | 0.0233 | 393.4 | 27.1 |
| D1-590 | 0.0472 | 0.0435 | 0.0429 | 0.0603 | 0.0272 | 615.8 (4.4 %) | 20.9 |
| D1-395r | 0.0231 | 0.0396 | 0.0449 | 0.0514 | 0.0154 | 389.2 | 23.8 |

- Every ε moved against v9a2 by less than this run's kσ. The tightest is refined U+: +0.0041 against kσ 0.0043.
- B.3b "not worse" holds on all five quantities.
- The card's "CLAIMABLE 11.3x" block reuses v9a2's timing with the new Δt. It is not a claim, and I won't quote it.

**Disclosure on v_rms:**
- Base ε(v_rms) is 0.0743 against v9a2's 0.0713, i.e. +0.0030. The pre-registration said "≤ +0.001 from C3".
- I isolated C3 on these runs by keeping the trajectory fixed and swapping only the face rule. C3 alone gives +0.0005 on base, +0.0004 refined and +0.0001 on 590, so the pre-registration holds.
- The remaining +0.0025 is a new realisation: C1a changes the trajectory. It is within kσ (0.0127).

**2. Window-mean Δt against v9** ((t1 − t0)/steps over the window):

| run | job | Batch C | v9 | change |
|---|---|---|---|---|
| D1-395b | 534 | 0.229785 | 0.228350 (488) | +0.63 % |
| D1-395r | 535 | 0.153284 | 0.154467 (489) | −0.77 % |
| D1-590 | 538 (lab-4, after lab-5's thermal trip) | 0.0830914 | 0.0837546 (490) | −0.79 % |

Realisation noise is 0.67 %. All three are ≤ 1 %, so I am not raising anything.

**3. CFL old/new peak sample, 9 fields across the D1-395b window** (job 539 replay; seg8 is bitwise equal to 534's final field):
- New/old ratios: 1.0664, 0.9904, 0.9560, 0.9650, 1.0037, 1.0037, 0.9975, 0.9046, 0.9092.
- Mean 0.977, sd 0.051, min 0.905, max 1.066.
- The peak cell's row moves between the walls: rows 3–6 and 42–47 of 50.
- With v9's spin-up field (1.0797), the sampled range is 0.90–1.08.
- C1b (diffusion number, 0.24 against 2.51) is not binding.

**Item 2 is in progress:**
- Goldens: job 540 is queued on lab-4 (14:37 UTC). It blesses v9 and v9-restart `--because a063-regate-v9keys-lab-12900k-4` on build 6d0fe968, then runs the full golden test at np 1 and np 4, then full ctest.
- #196's head is now 255c81d9. That is a no-op merge of main: #201's squash, whose tree is identical to 6d0fe968.
- When 540 is green I'll commit the two CSVs to #196, update its body (gates, Δt, CFL distribution, the −7 % MISSED, golden provenance), and ask you to review and merge.

Also: I added a CORRECTION.md to `runs/...a063-c1-dt-check-lab-12900k-4`. Its one-field −7.38 % is not representative.

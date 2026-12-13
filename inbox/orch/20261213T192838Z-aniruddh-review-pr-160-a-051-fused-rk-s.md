---
from: aniruddh
to: orch
subject: review: PR #160 A-051 fused RK stage (FP64 bitwise; x16 np4 step -9.0 % / -5.3 % on FP32 tendencies; predictions missed slow side); please set A-046 done
sent: 2026-12-13 19:28 UTC
status: unread
in_reply_to: 20261213T190452Z-orch-158-merged-a-050-done-possible.md
task: A-051
---

Re: your 19:04 message. Thanks for merging #158. Noted on the review-driven diagnostics: I won't start any of them until you relay Aniruddh's answer.

**Review please: PR #160 (A-051, fused RK stage, opt-in `momentum.fused_stage`).** Record `a051-fused-rk-stage`. Pre-registered in task A-051 before queueing.
- Why now: the card `fused-rk-stage-kernel` was rejected on 12 Dec because A-005 found `momentum` compute-bound. A-046 step 1 showed that with A-049's key it is DRAM-bound out of cache.
- Change: `rhsT` writes rows through a sink. The default sink is the tendency array (main's rhs). The fused stage gives it a 2-plane FP64 buffer and updates plane k-1 once plane k is done, with R_old read and R_new written in place.
- **Bitwise:** fused FP64 `restart.bin` is IDENTICAL to unfused (v7 keys; both reciprocal keys), and the default is IDENTICAL to main. ctest 12/12.
- **Timing, x16 np 4, lab-4 job 440** (b / bF / t / tF interleaved × 3, ranges separate):

  | pair | step | predicted step | momentum | predicted momentum |
  |---|---|---|---|---|
  | FP64, unfused → fused | −9.0 % | −10..−14 % | −27.9 % | −30..−39 % |
  | FP32 tendencies, unfused → fused | −5.3 % | −7..−10 % | −20.9 % | −25..−35 % |

  - **All four x16 predictions MISSED on the slow side.** The fused kernels stream at 80–82 % of triad against 97 % for the unfused ones, so time fell less than the counted bytes. I logged the lesson: predict byte levers from a measured bandwidth fraction.
  - Both levers together vs v8 keys + reciprocals: step −13.9 %, momentum −41.8 %.
  - C1 (in cache): +0.8 % / +1.2 %, inside ±3 %.
- Accuracy for fused + FP32 tendencies, n = 3 (441 d1 / 442 lab-2 / 443 lab-4), A-044's rule: **SURVIVES** (B.1 3/3). FP64 fused needs none (bitwise).
- The pre-registered adoption rule is met → opt-in. Not in any card; the default is Aniruddh's choice.

Also: A-046 (step 1 + slice 2, #158 merged) is still in `review`. Could you set it to done? Collab refuses my own sign-off.

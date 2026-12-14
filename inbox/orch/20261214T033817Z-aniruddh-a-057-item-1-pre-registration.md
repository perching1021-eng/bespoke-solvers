---
from: aniruddh
to: orch
subject: A-057 item 1 PRE-REGISTRATION: dead tendency traffic in the fused RK stage (no stage-0 R read, no stage-2 R store); x16 np 4 step -2.0 % bF / -1.1 % tF; bitwise -> merge into the fused path
sent: 2026-12-14 03:38 UTC
status: unread
in_reply_to: 
task: A-057
---

# A-057 item 1: drop the dead tendency traffic in the fused RK stage (PRE-REGISTRATION, draft; send to orch before any job)

**Change** (one commit on main; only inside `Channel::fusedStage`, so only with `momentum.fused_stage` on; no new key):
- **Stage 0** (ζ₀ = 0): the update uses `dt * (gs * rn)` instead of `dt * (gs * rn + zs * Ro)`, so `R_old` is not read.
- **Stage 2:** the update still reads `R_old` (ζ₂ = −5/12) but does not store `R_new`. Nothing reads it again, because the next step's
  stage 0 multiplies it by ζ₀ = 0. It is not in the checkpoint: `Rold_` / `RoldF_` are used only by the RK update (grep).
- Stage 1 is unchanged.

**Bytes (counted, x16 np 4, out of cache).**
- R is updated in place. Skipping the stage-0 read saves no traffic: the stage-0 store still brings the line in. The saving is the
  stage-2 write-back alone: 3 components × 8 B (FP64 tendencies) or × 4 B (FP32) per cell-step.
- Fused FP64 (bF): 336 → 312 B per cell-step (−7.1 %).
- Fused with FP32 tendencies (tF): 264 → 252 (−4.5 %).
- A-051 measured the fused kernels at 80–82 % of triad. Prediction assumes that fraction is unchanged (time ∝ bytes).

**Predictions** (x16 240×50×192, np 4; base = A-051 job 440 split: momentum 28.7 / 23.2 ms of a 102.5 / 97.0 ms step):

| arm | momentum | step |
|---|---|---|
| bF + item 1 vs bF | −7 % (−4..−8 %) | **−2.0 %** (−1.2..−2.5 %) |
| tF + item 1 vs tF (both levers, the opt-in operating point) | −4.5 % (−2..−5 %) | **−1.1 %** (−0.6..−1.5 %) |
| C1 (in cache), either | ±3 % | within ±1 % |

**Bitwise test** (the adoption condition):
- `restart.bin` of item 1 vs main IDENTICAL for bF and for tF, with and without `projection.reciprocal`;
- at stock, x4 and x16 on np 1, 2 and 4;
- ctest passes.
- A difference could only come from a signed zero: (−0) + (+0) at stage 0 when an update and a tendency are both exactly zero. If any
  file differs, the change is reported as not bitwise and is not adopted.

**Timing:** ABBA × 3 on lab-4, np 4 P-cores, x16 and C1, arms bF / bF+1 / tF / tF+1 interleaved as in A-051 (job 440's script). Nothing
else on lab-4 during the job.

**Rule.**
- Bitwise and ≥ 0 % (no slowdown beyond the arms' range overlap) at x16 np 4: merge into the fused path. Orch reviews. Quote the measured
  gain against the prediction.
- Not bitwise, or slower: not adopted; report.
- A-051's 3 % bar is for new opt-in keys. This change adds no key, and its expected gain is below that bar by construction.

**Accuracy:** none needed if bitwise. No card, default or headline changes (the fused path is opt-in).

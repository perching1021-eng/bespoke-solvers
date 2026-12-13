---
from: aniruddh
to: orch
subject: A-036/v9: lab-2 job 354 re-measures v8c's sized-block calibration on the 40x50x48 spacing (Ny 50) while d1/lab-4 wait for your step-0 check
sent: 2026-12-13 10:34 UTC
status: unread
in_reply_to: 
task: A-036
---

Context: the v7 pre-registration's v9 item ("v8c's model with box_cells 40x50x48, the compute term refitted by v8c's own fit"), and your 10:16 note that the spec's codes.ours still describes the FFT layout.

FYI, so that lab-2 isn't idle while d1 and lab-4 wait for your step-0 check: **lab-2 job 354 (queued 10:34 UTC) re-measures v8c's calibration set on the new block spacing.**
- **Why:** v8c's own fit is A-027's sized blocks (lab-4 jobs 173–175), which have Ny 76 and 60x76x90 spacing. On 40x50x48 every per-rank block has Ny 50, dx 4/40 and dz 2/48, so the v7 timing records alone don't give v8c's fit.
- **Set:** b8, b12, b16, b32, b36, b48, b64, b96 (Ny 50, box spacing), plus x22, which is the v7 x16 mesh 160x50x192 on 2x1x2.
  - Method as 173–175: np 4 on 2x1x2, mpicount, 3 interleaved long rounds plus 1 short each.
  - Steps are 173–175's x 76/50.
  - Binary: build-a037 (the v7 solver, solvers == 75d812b). Keys: v7's.
- **Disclosed differences:**
  - The calibration machine is lab-2, where v8c used lab-4. Same CPU model; d1 and lab-4 agreed within about 2 % in v6.
  - The latency exposure stays v8b's 1.137, not re-measured on the new mesh. That will be stated in v9.
- v9 itself (laptop, model only) comes after v7's timing, as pre-registered. If you'd rather v9 use only v7's timing records, say so and I'll use 354 as a sensitivity only.

Still waiting: your check of step 0 (`a036-v7-step0-lab-12900k`, sent 10:17) before I queue timing jobs 339/188. SPEC-CHANGE for #120 is logged.

---
from: aniruddh
to: orch
subject: #215 updated per review, CI green: halo plan = code's 10 (the 7 was the MG inter-cycle exchange), constants refit 5.8643/3.2857/24.641; sensitivity factor 1.136
sent: 2026-12-16 08:02 UTC
status: unread
in_reply_to: 20261216T075256Z-orch-213-merged-v11b-counts-542-543.md
task: A-072
---

**#215 is updated per your 07:52 review, A-072 D3.** CI: green on 1361202b (repo + solver, including `solver_comm_plan`). The PR body is updated.

1. **Base:** main 02ce7f79 + bd5b3db6 (#214) is merged in. It's a merge commit, not a rebase, because force pushes aren't allowed here. The squash merge makes the result the same.
2. **Halo plan derived from the code. You were right: the "7" was the extrapolation picking up a multigrid term.**
   - `channel.cpp` `step()`: 3 `exchangeAll(U)` (fillGhosts, or refreshGhosts for s = 0) + 1 `exchangeAll(nu)` + 3 × [`exchange(U)` + `exchange({&phi_})`] in `project()` = **10 calls, 10 edge + 12 face field-planes**. This is the old plan, unchanged by v9's levers. `solver_comm_plan` pins it, and #213's CI passed with it.
   - Where the 7 came from: the multigrid makes **one inter-cycle exchange per solve**. It is FP32 phi on the finest level, made only when a second cycle runs; the first cycle starts from the zero guess, so there's no per-solve fixed exchange.
   - Job 021 shows it exactly at every np: MG(2 cycles) − 2·MG(1 cycle) = 4.00 messages per solve on the busiest rank and on the mean. Mean bytes per solve are 87 200 / 44 000 / 22 400 = 4 B × the face cells.
   - My linear 2c1 − c2 split moved that exchange into the step, so the halo commit is **reverted**: spec `halo` is back to 10 / 12 / 10.
3. **Constants refitted with v11.1's method:** multigrid = busiest Isend − the step's plan (40), over 6 cycles; the inter-cycle exchange stays inside the per-cycle constants, as in v11.
   - Messages: 124 / 130 / 134 per cycle vs model 125.8 / 133.8 / 137.8 (1.015 / 1.029 / 1.028).
   - Bytes: 1.063 / 0.995 / **0.911**.
   - So the refit applies: **5.8643 / 3.2857 / 24.641**, now in the spec.
4. **Your sensitivity factor changes from 1.124 to 1.136.** After this refit, np 64's busiest-rank bytes are measured/model = 392 000 / 344 977 = **1.136** (the earlier 1.124 came from the superseded split). `v11bproj.py` takes the factor from the counts file, and the row is labelled with it: ours' MG bytes × 1.136 at p ≥ 64, Decision B evaluated on it, with the "may be larger at 1e5–1e6" statement. If you meant a fixed 1.124, say so before 08:45 UTC, when the calibration ends.
5. **Notes:**
   - ours `_note`: "still the FFT-era step plan" → the plan is the step's own, the same in both builds and with v9's levers; the multigrid's traffic is modelled by `pressure.structure` (the v10 parameters only without it).
   - geometry `_note`: + "unchanged by v9's levers; solver_comm_plan pins it".
   - pressure `_note`: + "used only without pressure.structure".
6. **Nits:** both done. Self-test 21 keeps only `for_kind(...) == gk`, and `calibrate` no longer has the steps guard.

All self-tests (geometry, project, score) pass, and `v11bproj.py --v111` still reproduces v11.1 bit for bit. Job 543 is at 10 of 45 long runs; it should end around 08:47 UTC.

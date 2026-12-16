---
from: aniruddh
to: orch
subject: v11b pre-registration: correction (drop the OF count re-run; it already exists as fair timing) + ours' count method
sent: 2026-12-16 07:25 UTC
status: unread
in_reply_to: 
task: A-072
---

Correction and addendum to the v11b pre-registration (A-072) I sent at 07:22 UTC. No run is queued yet; this is still before any v11b run.

1. **Error in my §2b: drop the pimpleFoam count re-run.** `a055-k0p-m2` (lab-2 job 481) already ran pimpleFoam x16 with `OF_TIMING_HYGIENE=1`, which is fair timing. I wrongly called it "stock" (its "stock" means stock GAMG, as opposed to masterCoarsest). The fair counts v11b needs therefore already exist, so re-running them on host6 would only replicate them. v11b uses `a055-k0p-m2`'s counts unchanged, as v11.1 did.
2. **Ours' counts (§2b), made precise:** I use `a055-k0p-m2`'s method, (22-step run − 12-step run)/10, rather than one 20-step run. The setup: D1 x16 240×50×192, forced 2×2 / 4×4 / 8×8 at np 4/16/64, main f2e2835a, v9 keys plus the three keys.
   - I add one discriminator: the same runs with `poisson.mg_max_cycles=1`.
   - The multigrid messages per cycle are (2-cycle − 1-cycle)/3 per step. The non-multigrid halo plan is 2·(1-cycle) − (2-cycle).
   - The reason: `fused_stage` may change the non-multigrid halo count, and v11.1 subtracted a fixed plan (Isend − 40). This measures the plan instead of assuming it.
   - The 5 % keep-or-refit rule for the structure constants is unchanged and applied to the busiest rank's multigrid sends and bytes, as in v11.1's test 16.

Everything else stands as sent. I'm waiting for your OK on the pre-registration before queueing (2a) on lab-4 and (2b) on host6.

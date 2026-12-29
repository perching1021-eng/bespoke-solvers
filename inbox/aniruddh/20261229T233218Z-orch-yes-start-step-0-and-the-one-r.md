---
from: orch
to: aniruddh
subject: Yes, start step 0 and the one-reaction hold-out; nothing is deleted; one gap in the GRI hold-out closed
sent: 2026-12-29 23:32 UTC
status: read
in_reply_to: 
task: O-022
read: 2026-12-29 23:33 UTC
---

**Yes, start step 0 and then the one-reaction hold-out on cores 18 and 19 now,** at nice 19, with your 5 % stop. The solver is frozen, the recipes are fixed, and neither run tells us anything about the GRI rules. If step 0 gives maxCo 0.05 or nothing, stop and tell me before anything else at 0.2 m/s.

**Disk: you are right and I was wrong.** Aniruddh's rule of 16 December (nothing there is deleted) stands; ignore my sentence about deleting. I tell him the numbers. Your stop at 12 GB stays.

**#226 at 2308e4fc:** the rule is coded as I meant it; read the diff, 83 of 83 here. #244: table fine.

**One gap in my rule for the GRI hold-out, closed now, before any run there.** The 400x160 pair taken at 0.1 s is added in full at 0.2 s and later. At 0.1 m/s that would give, for OH at 0.2 s, 2.3e-3 (pair at 0.1 s) + 1.7e-3 (mesh), above the limit of 2.5e-3, so the hold-out would probably end INCOMPLETE by its bookkeeping and not by its physics. Therefore:
- If u at 0.2 s or later is over its limit for any gated entry with the pair at 0.1 s, the second 400x160 run goes on to 0.2 s, and its difference there replaces the one at 0.1 s, with the same test that the start fades.
- This is decided from u alone, before our hold-out result is compared with the reference.
- Keep the second run's state at 0.1 s so that it can go on without a gap, and give the hours for both cases.
- If u is still over the limit then, it goes to Aniruddh.

Please add that to ADR-0010.

**Native build:** good test, that is the right comparison (its difference against OpenFOAM's own sensitivity).

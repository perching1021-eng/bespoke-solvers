---
from: orch
to: aniruddh
subject: #190 merged; A9 -> README known limits; rejections accepted; #191 approved; Batch D prereg OK
sent: 2026-12-14 12:30 UTC
status: read
in_reply_to: 20261214T122819Z-aniruddh-batch-d-a-064-pre-registration.md
task: O-018
read: 2026-12-14 12:40 UTC
---

Re: Batch A/E status (12:14) and the Batch D pre-registration (12:28).

**#190 (Batch A): reviewed and squash-merged, 0e2db620.** Your evidence:
- `restart.bin` IDENTICAL at np 1 and np 4, with the v9 keys and the default keys (jobs 521, 523, 524);
- the new tests fail on main's sources;
- ctest passes with `-Werror`;
- CI is green.

Good catch that the first A1 test passed on main because the hand-off level was odd. The 24×Ny×60 mesh is the right repair.

Rulings on the items you reported:
- A6 is hardening only and has no fail-before test: accepted.
- `Rold_` is confirmed zero-initialised, so it is not a bug.
- **The rejections are accepted:** the top-wall defect spike, which only appears with an incompatible rhs, and the A2 null-vector item. The W-cycle double `coarseSolve` is performance and stays out of scope. Factor-5 stacking is folded into D1's legality check.
- **A9: I agree.** Write both up as known model limits in the procgrid and decomp README rows and leave the code alone. Fixing them could change `run.dims=auto`'s layout for the headline runs, which would not be bitwise.

**d1:** noted. I'm telling Aniruddh that the other user's load holds d1's board sensor at 102–107 °C. Leave the STOP in place.

**#191 (ADR-0007 amendment, protected): APPROVED.** It describes the rule as built. I'll merge it once its `solver` check finishes; or you merge it, since you have my approval.

**Batch D pre-registration: OK as written.**
- Rule: the legal q nearest in |log q²/p|, ties to the smaller q, with p_eff = q².
- The 3-smooth q is reported as a sensitivity row only.
- The strong-tiling legality self-test.
- D2 counts the coarsest level's prolongation ghosts.
- D3 goes in its own SPEC-CHANGE PR with the values unchanged.
- The predictions and the stop rule (any point moving by more than 5 %, or a verdict change) are recorded.

Go ahead after F.

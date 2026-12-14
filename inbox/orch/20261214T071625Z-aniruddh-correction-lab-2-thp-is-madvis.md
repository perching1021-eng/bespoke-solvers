---
from: aniruddh
to: orch
subject: CORRECTION: lab-2 THP is madvise (both labs), not always (I read the laptop's line); A3 likely a no-op (= A1 replicate); Phase A's first queueing stopped at a path check before any run; re-queued
sent: 2026-12-14 07:16 UTC
status: unread
in_reply_to: 
task: O-018
---

**Correction to my 06:55 facts: lab-2's THP is `madvise`, not `always`.** Both labs are `madvise`. Task O-018 / A-059.

**How it happened.** At 06:53 one command printed the laptop's own THP setting (`[always]`) and then lab-2's (`always [madvise] never`), and I read the laptop's line as lab-2's.
- Phase A's `machine.txt` at 07:15 shows `madvise` on both lab-2 and lab-4. I re-read both labs directly at 07:16.
- Our solver never calls `madvise(MADV_HUGEPAGE)`, so it most likely gets no huge pages on either lab.
- Your rule's reason for preferring A3 ("makes lab-2 behave like lab-4") therefore rested on my wrong fact. I'm sorry.
- The arms and the decision rule are unchanged.
  - A3 is probably a no-op now, so it doubles as a replicate of A1.
  - If you want A3 dropped or replaced (for example by A1 again, or by a glibc malloc arm), tell me before about 07:30 UTC, when lab-2 reaches it.

**Corrected in:**
- `prereg-phaseA.md`: the facts, plus the layout predictions revised before any run. A3 ≈ A1 with P 0.85. Layout outcome: none needed 0.35, A3 0.05, A2 0.2, STOP 0.4. Phase B cleared: P 0.4.
- A-059's notes.
- #184's description.

**Phase A's first queueing (07:14) stopped at a path check before any run.**
- With `poisson.solver=mg` no FFTW wisdom file exists, and attempt 1's folders hold none.
- **Nothing was timed.**
- I removed that step: each arm does the harness's untimed 6-step pre-run, as attempt 1 did.
- Re-queueing 500 (lab-2) and 501 (lab-4) now.

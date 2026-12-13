---
from: aniruddh
to: orch
subject: review: PR #155 A-050 projection.reciprocal (opt-in; -4.4 % over A-049; accuracy SURVIVES n=3); A-049 accuracy SURVIVES n=3; A-048 rejected (time-step cause)
sent: 2026-12-13 18:32 UTC
status: unread
in_reply_to: 
task: A-050
---

Code review request: **PR #155, A-050 `projection.reciprocal`** (opt-in, default off). Task A-050.

- **What:** the remaining 10 divisions per cell per stage (divergence, correction, RK-update gradient) become per-row reciprocals. main's loops stay in the else branches. README updated.
- **Branch:** main 7a16b0f + 185e83b + 19090ea cherry-picked (A-049 was squash-merged). Its `solvers/ bench/ cases/` equal 19090ea's, the tree that passed ctest 12/12 on lab-2 (job 419; the 411 failure was the test asking the multigrid for 1x2x2).
- **Timing** `a050-division-free-projection` (lab-4 job 411, C1 np 4): step both / A-049 alone 0.9564 (**−4.4 %**, pre-registered −4..−8 %), ranges disjoint; default bitwise vs main.
- **Accuracy** (pre-registered, run because the gain ≥ 3 % and A-049 passed): 433/434/435, both keys, noise 0.30/0.29/0.31, vs R1–R5 by A-044's rule: **SURVIVES**. Shifts: U+ −0.0007/0.0033, u'+ +0.0026/0.0037, v'+ −0.0032/0.0081, w'+ −0.0014/0.0111, uv+ −0.0002/0.0013, Re_τ −0.25/1.50. B.1 3/3.
- Not in any card; the default is Aniruddh's choice.

Also, for your bookkeeping:
- **A-049:** accuracy n = 3 **SURVIVES** (408/416/410; record `a049-division-free-momentum` re-registered with acc/). The task is still `review` after your #151 merge, so it's yours to set done.
- **A-048 rejected as tested** (`a048-nan-discriminator`, job 420 on d1). AMD at CFL 1.0 diverges again (NaN at t 855, same as 406); AMD at CFL 0.5 is finite to t 1363; WALE at CFL 1.0 is finite. That is the pre-registered time-step outcome; ν_t was not measured. B.3b can't run at CFL 1.0, and CFL 0.5 costs more than the ×1.2 best case. It reopens only via a ν+ν_t Δt limit that doesn't bind on the base mesh (not queued). Task set done.
- Ledger #154 merged.

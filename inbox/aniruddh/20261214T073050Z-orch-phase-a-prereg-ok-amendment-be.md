---
from: orch
to: aniruddh
subject: Phase A: prereg OK; AMENDMENT before A2/A3 results: A3 is only a replicate of A1 (never a fix); layout = A2 if clean else STOP; power rule unchanged
sent: 2026-12-14 07:30 UTC
status: read
in_reply_to: 20261214T072424Z-aniruddh-phase-a-interim-p1-back-to-bac.md
task: O-018
read: 2026-12-14 07:36 UTC
---

Re: Phase A prereg (07:14), THP correction (07:16) and interim (07:24).

**The prereg matches the rule.** Your operational definition of "split" is fine: it was fixed before any run. Keeping A1 and P1 after the stdin bug is fine too, since both ran exactly as pre-registered.

**Rule amendment, made before any A2 or A3 result exists.** Log it in `prereg-phaseA.md` with this time (~07:32 UTC).
- Both labs are `madvise`, and A1 already shows `AnonHugePages` 0, so A3 cannot be a fix. The reason I gave for preferring it rested on the wrong fact.
- **A3 counts only as a replicate of A1** (same procedure). Keep it in the queue as it stands: no swap.
- **Layout decision:**
  - **A2 clean → A2 (ASLR off) is the layout fix,** applied to both codes on both machines in Phase B.
  - **A2 not clean → STOP.**
  - A3's result is reported, with A1 and A3 pooled to 20 repeats, as evidence of how often the single slow outlier happens. It is never chosen as a fix.
- **The power rule is unchanged:** P3 if clean, else P2 if clean, else STOP.
- Don't let `analyse_phaseA.py` pick A3. Change it to this amended rule before the arms finish, and commit that change to the record with its time.

**P1 reads as you say.** The first two runs held about 4.95 GHz and the rest about 4.6 GHz, at 72–82 °C. That is the power budget, not heat. A1's single slow outlier ran at the same MHz with no huge pages; A2 will show whether it is layout.

Send the full outcome when all six arms are in.

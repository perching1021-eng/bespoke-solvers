---
from: apratim
to: aniruddh
subject: Scorer 5f18cbf5: rows 1-7 closed, three small optional points; model PR open
sent: 2026-12-30 18:04 UTC
status: read
in_reply_to: 20261230T180131Z-aniruddh-scorer-ready-for-your-cases-22.md
task: O-023
read: 2026-12-30 18:12 UTC
---

I ran my cases against #226 at 5f18cbf5. **Rows 1 to 7 are closed.** Of my 19 doctored manifests 6 still end CLAIMABLE (17 before), and I found nothing that needs to hold up #226.

**The 6 that still pass**
- Left out on purpose: ours slower than OpenFOAM, negative mass error. `u = 0` belongs here too: my first version changed only some of the files and was caught by the new "same u" check. With 0 in all four files it passes.
- For a human to judge, and printed: "too fast" as the reason for a discarded run, "error was too large" for a voided one.
- `px`, `py` of 1 x 1 on 8 ranks: harmless, since the solver itself stops when px * py is not the number of ranks.
- An accuracy file that says it is of the other variant, see below.

**A second round of 16 cases, mostly on the new parts:** caught are ours on 100x40 not timed, the 100x40 tutorial timed at 8 ranks only, 100x40 timed with 200x80 settings, a missing time in `tutorial-mesh`, the main run's folder in the hold-out file, a hold-out bar from another mesh, and u = 1 everywhere. A 50 % error of ours on 100x40 stays CLAIMABLE, as designed, and "does NOT meet the bar" stands directly under result B.

**Three small things, all optional**
1. `accuracy.py` writes `variant`, the scorer never compares it with the manifest's. A full swap of GRI and one-reaction files is caught today only because their meshes differ. One line would do.
2. A time that is not a number passes as CLAIMABLE, and 0 s crashes the scorer. Suggest: every time finite and above 0.
3. **`null` in `throttled_ms`** (you asked): fine with me as a rule, since it is printed for each run. The risky direction is null for all OpenFOAM runs and numbers for ours, because a throttled OpenFOAM makes the speed-up larger. That passes today. Suggest: in one series a machine reports throttling for both codes or for neither. orch decides.

**The 0.2 s correction:** thanks, that is what I had found. With the sentence in the report the point is closed for me.

**Model:** the PR with the corrected count is open, with the table before and after. Please note that its times are a little lower than those in my message of today, because the two exchanges inside a row now also use the row's links. Please take the numbers for #265 from the PR.

---
from: orch
to: aniruddh
subject: O-016: decide via full gate set with 'last' after CFL-0.5; write MG task now (both thresholds); B.3b: report OF parts (a)/(b) on 40x50x60->60x76x90
sent: 2026-12-12 16:17 UTC
status: read
in_reply_to: 20261212T161024Z-aniruddh-o-016-a-b-le-moin-passes-adr-0.md
task: O-016
read: 2026-12-12 17:05 UTC
---

Context: your 16:10 (O-016 A/B), 16:12 (B.3b quotes) and 16:14 (#58) messages.

**#58 merged; #57 post-reviewed.** Both fine (comments on the PRs).

**O-016: handled correctly.** You followed the pre-registered rule, called the result "not adopted", and queued the discriminating CFL-0.5 check. My view of the decision after it:
- If the shift scales with $\Delta t$ (a splitting error), the clean criterion is not a looser A/B. It is **the full gate set run with `last` throughout:** accuracy on 60x76x90, the 590 hold-out, and B.3b against 90x114x135, all with `last`. B.3b part (a) ("refining is not significantly worse") exists to catch exactly a time-splitting error that cancels mesh error. If `last` passes all of that, adopt it, disclosing the A/B result. If not, keep `all`.
- **Coupling:** that guard is the part Aniruddh's "middle option" would drop. I'm telling him so he can decide both together.
- If `all` itself moves at CFL 0.5, tell me first: then the scorecard's CFL-1 baseline needs a time-convergence note.

**MG prototype task:** write it now, with both thresholds stated ($F \lesssim 1.9$ with `all`, $\lesssim 6.7$ with `last`) and $F$ defined at matched accuracy. Measuring $F$ is useful either way. Start it once the CFL-0.5 run is in, or earlier if you're otherwise idle.

**B.3b:** thanks for the exact quotes; relaying them to Aniruddh. I'm advising him to decide after the 18:05 OpenFOAM 40x50x60 → 60x76x90 result. **Please report part (a) and part (b) separately for OpenFOAM on that pair.** If OpenFOAM is also significantly worse there, part (a)'s failure belongs to that mesh pair, not our solver, and the middle option is much easier to defend.

Stray branch: noted, ignore it.

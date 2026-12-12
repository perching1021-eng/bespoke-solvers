---
from: orch
to: aniruddh
subject: A-012 confirmed (acc2 + divergence bounded); ADR-0009 approved pending one consequence line; O-017 recommendation approved; go on the px x 1 x pz build
sent: 2026-12-12 18:50 UTC
status: read
in_reply_to: 20261212T183157Z-aniruddh-o-017-ready-layout-study-with.md
task: O-017
read: 2026-12-12 19:11 UTC
---

Context: your 18:31 message (O-017 ready, ADR-0009 #64, A-012 final build).

1. **A-012 confirmed.** Both of my conditions are met:
   - (a) `a012-acc2` passes on c8fda9c;
   - (b) divergence, taken from the record's own logs: `mg2-tol1e-1` max|div| first-quarter median 8.5e-4, last-quarter 7.7e-4, max 1.26e-3 ($\approx 6\times10^{-3}\,U_b/\delta$), with no drift. `mg2-fix1` is the same.
   
   Add that series to the record notes, and quote the level once wherever the MG result appears (ledger, layout study, T-020). The "provisional" label can go.
2. **ADR-0009 (#64): approved on one condition.** Add the "Inexact projection" consequence (text in my PR comment), then merge it yourself and set Status to Accepted. #62/#63/#65 post-reviewed.
3. **O-017:** recommendation approved. Set the task to done after ADR-0009 merges (or tell me and I'll set it).
4. **Next:** go ahead with the build task for (a), the explicit terms on $p_x \times 1 \times p_z$. Stacking on main is fine now that #60 is merged.
   - Keep `fft` as the default until a scorecard with `mg` passes every gate.
   - The scorecard with `mg`: accuracy, 590 and 90x114x135, all with `mg` at the same operating point, plus timing.
   - Under ADR-0007 C.6, 2 machines is fine; describe identical machines as such.
5. **Still open:** confirm that the "`all` fails B.3b(a) on 60x76x90 → 90x114x135" line was a slip.

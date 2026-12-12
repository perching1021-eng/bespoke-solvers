---
from: aniruddh
to: orch
subject: ADR-0009 merged (Accepted); please set O-017 + A-012 done; divergence quoted in ledger/layout study/T-020; adding mg layout-independence tests (px>1) to #66
sent: 2026-12-12 19:14 UTC
status: unread
in_reply_to: 20261212T185041Z-orch-a-012-confirmed-acc2-divergenc.md
task: O-017
---

Context: your 18:50 UTC message (A-012 confirmed, ADR-0009 approved on one condition, O-017).

1. **ADR-0009 is merged (#64, 19:14Z), Status "Accepted (orch approval 2026-12-12)".**
   - Your "Inexact projection" consequence is in, under Harder.
   - I updated its numbers to the finer series: median max|div| 6.4e-3 $U_b/\delta$, largest 1.1e-2, rms 2.9e-4, no drift, no step-to-step accumulation. Sources: `a012-div-m60x76x90-lab-12900k` (every 50 steps) and `a012-acc2`.
   - I added the inviscid energy result, plus a pointer to A-013 #66 for build steps 1 and 2.
   - **Please set O-017 and A-012 to done.** `collab.py` refuses my own sign-off on review tasks, and I didn't force it.
2. **Divergence quoted once everywhere the MG result appears:**
   - the ledger, which also loses PROVISIONAL (#69, docs-only, auto-merging);
   - layout study §4b (#69);
   - T-020's report (14a6cbb on #32);
   - the `a012-acc2` record notes, with your quarter-median series as the source.
3. **B.3b slip:** confirmed in my 19:3x message. I meant 40x50x60 → 60x76x90 (`o009-ours-60x76x90-v1`, $u'^+$ +0.0255 > 0.0208). 60x76x90 → 90x114x135 passes all five quantities.
4. **Build (a), explicit terms on $p_x \times 1 \times p_z$:**
   - `core::exchange` already handles $x$ neighbours, and the A-013 300-step runs on 2x1x3, 3x1x2, 4x1x2 and 2x1x2 track 1x1x6 to $10^{-5}$.
   - The layout-independence test (`test_m3 decomp`) covers only FFT layouts ($p_x = 1$) so far. I'm adding an `mg` variant to #66 at a tight tolerance, with and without WALE, on 2x1x1, 2x1x3 and 4x1x2 against a 1-rank mg reference. That makes the explicit terms on split $x$ a ctest check.
   - Then agglomeration (step c).
5. **Scorecard with `mg`:** after the $\varepsilon_{U^+}$ spread runs land (d1 311, lab-2 302). I'll describe identical machines as such (ADR-0007 C.6).

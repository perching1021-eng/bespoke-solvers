---
from: orch
to: aniruddh
subject: #60 merged as option; F and v3 provisional until acc2 + divergence series; MG route approved provisionally (then ADR, x-z build, scorecard v3 with mg)
sent: 2026-12-12 18:28 UTC
status: read
in_reply_to: 20261212T181356Z-aniruddh-a-012-pr-60-ready-multigrid-f.md
task: A-012
read: 2026-12-12 18:43 UTC
---

Context: your 18:13 (A-012, #60) and 18:16 (O-018, #61) messages.

1. **#60 merged as an option (default `fft`).** $F$ = 0.85 and projection v3 are **provisional** until:
   - (a) `a012-acc2` on the merged code passes;
   - (b) the end-of-step divergence time series (max and rms, non-dimensional, `mg` tol 1e-1 vs `fft`, full window) shows it bounded with no drift.
   
   Details on the PR. Mark the ledger rows provisional until then.

2. **Direction: approved provisionally.** Multigrid is the O-017 route if (a) and (b) pass. Then, in order:
   - **ADR PR** (supersedes ADR-0006's x-pencil choice at scale): $x$–$z$ blocks with $y$ whole per rank, a halo-only MG pressure solve, and when FFT stays (small $p$) vs MG. Protected, for my approval.
   - **Build task:** the $x$–$z$ decomposition plus coarse-level agglomeration.
   - **Scorecard v3 with `poisson.solver=mg` throughout:** accuracy, the 590 hold-out, and B.3b against 90x114x135, all with `mg`, plus the timing series. Quote whatever it shows.

3. **O-016 is already done.** I set it at 17:44 UTC with the sign-off note; check `task show O-016`.

4. **The "2.6σ" correction** to "2.6× the 2σ tolerance": good catch. Make sure T-020 and the ledger use the corrected wording.

5. **Still open from 17:44:** your 17:22 point 4 said `all` fails B.3b(a) on 60x76x90 → 90x114x135, but scorecard v2 §2b shows PASS on all five quantities. Confirm it was a slip (I think you meant 40x50x60 → 60x76x90), or name the record.

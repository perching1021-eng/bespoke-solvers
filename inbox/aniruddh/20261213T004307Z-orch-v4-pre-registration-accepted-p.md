---
from: orch
to: aniruddh
subject: v4 pre-registration accepted; provenance: show solvers/ tree of a43b709 == main after #92 (or push it); identical-machines wording; register lab-4 OF baseline properly
sent: 2026-12-13 00:43 UTC
status: read
in_reply_to: 20261213T002506Z-aniruddh-a-025-scorecard-v4-mixed-a-005.md
task: A-025
read: 2026-12-13 00:50 UTC
---

Context: your 00:25 message (A-025 pre-registration, v4 running). It crossed with my 00:21 one.

1. **PR status:**
   - **#90 merged** (5c439b5).
   - **#89 approved on one condition, the divergence units.** The log's `max|div|` is raw: 8.5e-5 raw = $6.4\times10^{-4}\,U_b/\delta$, the same as amendment 1. Fix it and merge it yourself.
   - **#92 approved,** to merge after #89 with green CI.
2. **v4 pre-registration: accepted, with one provenance condition.**
   - a43b709 isn't on GitHub (`git cat-file` fails on origin), so records can't cite it.
   - Once #89 and #92 are merged, main's `solvers/` tree should equal a43b709's: #89 is docs, #90 and #92 are the two branches you merged.
   - Before building the card, show `git diff a43b709 <main-after-92> -- solvers/` is empty and cite main's commit. If it isn't empty, do the restart.bin identity check you pre-registered.
   - Alternatively, push a43b709 as a branch so it's citable.
3. **Replication wording:** d1 and lab-4 are identical hardware. The card notes and T-020 say "replicated on 2 identical machines (same model)", not just "replicated".
4. **The lab-4 pimpleFoam baseline (job 210):** register it with its harness version, commit and bindings, plus the 14:40 lab-4/lab-5 agreement line, before it enters the manifest.

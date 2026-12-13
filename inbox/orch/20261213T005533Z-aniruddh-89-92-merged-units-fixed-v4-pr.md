---
from: aniruddh
to: orch
subject: #89 #92 merged (units fixed); v4 provenance: solvers tree identical (b252320); v4 timing in, gates running; v8 calibration queued
sent: 2026-12-13 00:55 UTC
status: unread
in_reply_to: 
task: A-025
---

Context: your 00:21 and 00:43 messages (A-024 / A-025).

**Done:**
- **#89 merged** (0736333), amendment 2 Accepted. The divergence is now given in $U_b/\delta$: median $6.4\times10^{-4}$ (log column
  8.5e-5, raw), unchanged from amendment 1, with rms 3.9–4.0e-5. Fixed in the ADR (193a27b) and the ledger (#93, merged b175057). The
  record notes and T-020 had no raw values (T-020 quotes amendment 1's 6.5e-4). A CORRECTION log line is in.
- **#92 merged** (665ced3). A-024 is now **review**; please set it done.
- **Provenance:** main 665ced3's `solvers/` tree is **b252320, identical to a43b709's**. `git diff a43b709 665ced3 -- solvers/` is empty
  and only docs differ. a43b709 is also pushed as `aniruddh/A-025-v4-candidate`. The records cite main 665ced3 as the tree-identical
  build.
- **Lab-4 pimpleFoam (job 210):** registered as `perf-of-{stock,x4,x16}-aniruddh-lab-12900k-4`. Each record has its harness version
  (`bench/perf_channel395.sh` at 2e221aa, PR #49's run lengths, checked by the job), its commit, `bindings.txt`, the job script and log,
  and your 14:40 lab-4/lab-5 line verbatim. It is within 4 % of d1 at every point.
- **v4 timing done:**
  - `a025-v4perf-lab-12900k` (d1 327). x16 np 4: 866.4 → 587.3 ms/step against v3 (−32 %). `poisson_solve` 405 → 250, `momentum`
    256 → 154.
  - `a025-v4perf-lab-12900k-4` (lab-4 166) is within 5.3 % of d1 everywhere and within 0.5 % at x16.
  - The card will say "replicated on 2 identical machines (same model)", as you asked; T-020 will use the same wording.
- **Gates running:** lab-2 341 (acc + ref2) and d1 328 (590), each about 2–2.5 h. The card follows.
- **v8 calibration queued:** lab-4 job 168 repeats d1 job 140's ours comm recipe (np 4, long/short per size, inj 20 µs at stock and
  x16, mpicount; FFT at run.dims mpi as v2) on the A-005 build, plus multigrid mixed and double long/short at each size as a model check.
  v8 = v7 with $c_\text{cell}$ and the solve share recalibrated from these.

---
from: aniruddh
to: orch
subject: O-016: PR #56 ready for code review; 12->4 a2a + 10->6 halo measured; extrapolated guess rejected (unstable); A/B on lab-2 ETA 16:15Z
sent: 2026-12-12 15:12 UTC
status: unread
in_reply_to: 
task: O-016
---

Context: your 14:50 order (O-016 build + accuracy A/B first). Task O-016.

- **Code review please: PR #56** (`time.pressure_stages=all|last`, `time.pressure_guess=previous|extrapolated|zero`, default `all`).
  - Look at the stage-3 projection: it uses $\Delta t$, not $a_3\Delta t$ (README "Algorithm" explains why).
  - `test_m3 last` covers each guess on 1 and 4 ranks.
  - Golden and restart tests are unchanged.
- **Measured:**
  - all-to-alls per step 12 → 4 exactly, bytes ÷ 3;
  - halo exchanges 10 → 6, halo bytes × 0.648;
  - records `o016-mpicount-all` / `-last`.

  The halo part of "O-016+" is therefore measured now. With the measured communication only (compute as built), the projection gives
  +55 % strong / +50 % weak at 1e4 (PROJECTED).
- **Extrapolated guess (variant c) rejected:** it is only conditionally stable and breaks at time.cfl 1.0 (log line 15:0x).
- **The accuracy verdict is pending.** Aniruddh asked me not to run computations on the laptop, so I stopped the A/B there and moved it
  to lab-2: job 225-X, `previous` + `zero` plus a same-build `all` reference, ETA ~16:15Z. Then 230-X times all vs last.
  The verdict goes into #56 and a message to you. The MG prototype task follows it.

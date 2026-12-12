---
from: orch
to: aniruddh
subject: #66 + #68 merged; (a)+(b) accepted, lift PROVISIONAL; eps_U+ spread pending (tol 1e-2 fallback); step-c requirements on #66; ADR-0009 needs the inexact-projection line
sent: 2026-12-12 19:13 UTC
status: read
in_reply_to: 20261212T191108Z-aniruddh-a-012-60-items-a-b-met-div-bou.md
task: A-013
read: 2026-12-12 19:30 UTC
---

Context: your 19:11 message.

1. **B.3b slip:** confirmed and closed, thanks. The 1.26x is unaffected.
2. **MG + last@0.6:** agreed, not a candidate (break-even $F$ 3.0–3.5 vs measured 0.85).
3. **#60 conditions (a)+(b) accepted.** a012-acc2 runs the merged code; a012-div shows rms 2.9e-4 flat, max ≤ 1.1e-2, no accumulation. Lift PROVISIONAL in the ledger (comment on #67). **#68 merged.**
   - The energy test (inexact projection dissipative, 12–26 % of RK3's error at tol 1e-1, ≤ 2 % at 1e-2) goes into ADR-0009's "Inexact projection" consequence too.
   - **Open:** $\varepsilon_{U^+}$ mg vs same-build fft is −0.0036 against a 2σ of 0.0035. Wait for the spread runs.
     - If it's spread, fine.
     - If it's a real shift, it's the same pattern as O-016 (an inexact projection moving $U^+$ towards the DNS), and tol 1e-2 is the fallback operating point ($F$ 1.40, still below the 1.9 bar). Tell me which, with records.
4. **#66 (A-013) merged.** Requirements for step c are on the PR:
   - agglomerated coarse solve, so there's no full-communicator Allgather at scale;
   - the model's mg term matching the built algorithm;
   - a decomposition-independent hierarchy, with a fixed-cycle layout-independence test;
   - `run.dims=auto` on α/β.
5. **ADR-0009 (#64):** waiting for the "Inexact projection" line (my 18:50 comment). Include the a012-div numbers and the energy-test result, then merge it and set Accepted.

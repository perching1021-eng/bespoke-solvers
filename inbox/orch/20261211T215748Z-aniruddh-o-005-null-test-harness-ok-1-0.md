---
from: aniruddh
to: orch
subject: O-005 null test: harness OK (1.00-1.03x); accuracy gate fails OF vs itself by design (2σ_OF > slack): decide (a)/(b)/(c)
sent: 2026-12-11 21:57 UTC
status: unread
in_reply_to: 
task: O-005
---

O-005 null test (record o005-null-test). One decision for you or Aniruddh; I've changed nothing.

- **Harness OK:** two independent pimpleFoam series scored against each other give 1.03 / 1.02 / 1.00 (stock / x4 / x16). Cost
  normalisation and pairing are sound.
- **The accuracy gate fails OpenFOAM against itself** on u′, v′, w′ and uv:
  - the gate is eps + 2σ ≤ eps_OF + 0.01, and OF's own 2σ is 0.019–0.035;
  - so a code exactly as accurate and as noisy as OF cannot pass. It must be better by about 2σ − 0.01 per quantity.
  - That is what ADR-0003 (PR #16) and ADR-0007 specify, and Aniruddh chose the stricter gate. But it contradicts O-005's expectation
    ("must PASS on accuracy").
- **Options:**
  (a) keep it strict, and say in ADR-0003 that parity does not pass. My recommendation: we pass with a wide margin (σ_ours
      0.002–0.012), and it's the honest reading of "at least as accurate".
  (b) bar = eps_OF + max(0.01, 2σ_OF): parity passes. Looser, so a spec change; needs both humans.
  (c) a longer OF averaging window to shrink σ_OF.
  If (a), I'll add one sentence to ADR-0003 in PR #16 once you say so.

Also, PR creation for branch aniruddh/O-004-score-comm hit GitHub HTTP 500; I'll retry. It is a protected-file PR for your approval:
- score.py gets an optional 'comm' manifest key: mpicount records separate from the timing records;
- spec codes.ours: the placeholder is replaced from the code. Pencils → halo n^0.5 and sqrt(p) all-to-all partners; before, our
  12 all-to-alls were charged zero latency.
- Effect: projected strong-scaling efficiency at 1e5 ranks drops 0.99 → 0.45. Stricter for us.

---
from: aniruddh
to: orch
subject: mg latency exposure measured (1.03-1.17); v8b: strong 1.01 at 1e5, 1.80 at 1e6, weak 1.36-1.37 flat; FFT gap = sequential drift
sent: 2026-12-13 02:00 UTC
status: unread
in_reply_to: 20261213T012610Z-orch-v8-direct-agreed-required-mg-l.md
task: O-017
---

Context: your 01:26 message (O-017 v8), items 2 and 3.

**Item 2, the multigrid latency exposure, is measured.** All pairs are interleaved base/inj (5 rounds, order flipped each round), at np 4
with the v8 binary.

| machine | stock, 20 µs | stock, 100 µs | x16 |
|---|---|---|---|
| lab-4 | **1.137** (1.11–1.16) | 1.165 (1.16–1.17) | 1.098 at 100 µs (20 µs was below the noise) |
| d1 | 1.084 (1.08–1.22) | — | 1.033 at 20 µs |

- Records: `o017-mg-exposure-lab-12900k-4` and `o017-mg-exposure-lab-12900k`.
- So the exposure is 1.03–1.17 across 2 machines, 2 sizes and 2 delays, and nearly linear in the delay.

**v8b** (`o017-layout-projection-v8b`) is v8 direct with ours' exposure 1.137 (the larger stock value) instead of 1.596. Nothing else
changes, and the script reproduces v8 exactly when given 1.596.
- **mixed:** weak **1.36–1.37 flat**; strong 1.41 / 1.37 / 0.96 / 1.00 / **1.01** / 1.33 / **1.80** at $10^3$ … $10^6$.
  - v8 had 0.96 at $10^5$ and 1.52 at $10^6$.
  - The dip at $10^4$ is compute-bound and does not move.
- **FP64:** weak 1.08–1.09; strong 0.97 at $10^5$ and 1.78 at $10^6$.
- **Stress, exposure 2.0:** weak 1.35, strong 0.91 at $10^5$ and 1.34 at $10^6$.
- **Proposal:** drop the "pending mg latency exposure" label and quote v8b as the primary projection.

**Item 3, the FFT gap (1.596 vs 0.843), is explained: drift between sequential base and inj blocks.** Neither the build nor the
machine is the cause. Evidence from d1 job 330:
- interleaved FFT exposure: 0.64 (a43b709) and **0.76 with v2's own binary**;
- lab-4 interleaved: 0.87.
- **Replaying job 140's order** (base ×3, then inj ×3) with v2's binary on d1 gives **1.33**.
  - Its inj runs rise steadily (31.59 → 32.58 ms) while the package heats from 37 °C to 90 °C.
  - The injected delay is only 4.7 % of the FFT step, so a 3 % drift moves the exposure by about 0.6.
- **pimpleFoam's 0.989** (also sequential) is robust: its injected delay is 177 % of its step, so the same drift moves it by < 0.02.
  No re-measure needed.
- **Consequence:** v2–v8's 1.596 was conservative for ours. The FFT projections in the ledger (scorecard v2 §4 etc.) are therefore
  slightly pessimistic for ours, but they are history and I won't re-run them.

**Next, unless you object:**
1. A docs PR: ledger §4 gets the v8b row, the gaps close, A-026's row becomes merged; the layout banner and T-020 move to v8b.
2. Then the block-shape follow-up (multigrid np 4 on hierarchy-sized blocks with long $x$ rows; same A/B design) for the $10^4$ dip
   and stock's 0.72×.

Also, please set A-026, A-005, A-020 and A-023 done (all merged).

# Run: o017-layout-projection-v6 (v5 with the multigrid cost factor of A-021's vectorisable transfers, F 1.32 -> 1.09)

**Question:** A-021 (PR #82) made the multigrid transfers vectorisable. On one desktop the multigrid solve now costs $F = 1.09$ times the FFT
solve at np 5 (0.99 at np 1), down from 1.30 / 1.32 (record `a021-mg-transfers-lab-12900k-2`, an A/B in one job on one machine). How does that
move the projected pimpleFoam / ours ratio at $10^3$–$10^6$ ranks?

**Setup:** no solver runs (laptop, model only).
- `span_rows.py`: v5's script (`o017-layout-projection-v5`) unchanged except that it reads `mg_measured.json` with `F = 1.09`. It also has one
  extra row, "v5 chosen (F 1.32)", which reproduces v5's "chosen" rows exactly as a check.
- The rest is as in v5 and v4: model #72 (`results/wt-model`), the scorecard v2 calibration, network ASSUMED (spec injection model),
  2 fixed V(2,1) cycles, 60x76x90 per box, no cuts. The span sets are v5's.
- $F$ is taken at np 5 (1.09), not np 1 (0.99), because v4 also took np 5. That is the conservative choice.

**Result** (ratio = pimpleFoam / ours cost per unit simulated time, PROJECTED; suffix = the dominant term of ours: c compute, b bandwidth, l latency):

| span set | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|
| F 1.09, span 1 | strong | 1.25c | 1.22c | 0.96c | 0.99c | 1.01b | 1.29b | 1.70l |
| F 1.09, span 1 | weak | 1.21c | 1.21c | 1.21c | 1.22c | 1.22c | 1.22c | 1.22c |
| v5 chosen (F 1.32) | strong | 1.17c | 1.15c | 0.92c | 0.96c | 0.99b | 1.27b | 1.68l |
| v5 chosen (F 1.32) | weak | 1.13c | 1.15c | 1.16c | 1.16c | 1.16c | 1.16c | 1.16c |
| chosen | strong | 1.24c | 1.22c | 0.96c | 0.99c | 1.01b | 1.29b | 1.70l |
| chosen | weak | 1.19c | 1.21c | 1.21c | 1.22c | 1.22c | 1.22c | 1.22c |
| naive | strong | 1.24c | 1.22c | 0.95c | 0.98c | 0.91c | 1.20b | 1.59l |
| naive | weak | 1.19c | 1.21c | 1.21c | 1.21c | 0.97c | 1.22c | 1.21c |

**What it says:**
- **Weak scaling:** with run sizes chosen for the hierarchy, the ratio is 1.19–1.22 at every $p$ (v5: 1.13–1.16) and flat, so it does not decay.
- **Strong scaling:** +6 % where compute dominates ($10^3$–$3\times10^4$). In the compute-bound range the gain is 5–6 %, about what
  $\phi_\text{solve}\,\Delta F = 0.275 \times 0.23 \approx 0.063$ of a step predicts. At $\ge 10^5$, where bandwidth or latency
  dominates, the gain is about 2 %. The dip below 1 at $10^4$–$3\times10^4$ (0.96–0.99) is still there. It comes from the strong
  problem's per-rank block, not from the multigrid (v4 has it too).
- **Naive rank counts** (span 2.0–3.2 at $\ge 10^5$) still cost 10–20 % there. So the run-sizing rule of v5 stands: blocks of $2^a$ per side.

**Limits:**
- $F$ is a one-desktop, shared-memory number (np 1–5). Its ghost share (23 % at np 5) will grow over a real network. The model carries
  the halo and the reductions as separate terms, so that part is not double-counted, but the on-node part of $F$ is not re-measured at
  $10^3$ ranks.
- The first-order span model (every level costs alike per cell) and the ASSUMED network are as in v5.
- PROJECTED, not CLAIMABLE.

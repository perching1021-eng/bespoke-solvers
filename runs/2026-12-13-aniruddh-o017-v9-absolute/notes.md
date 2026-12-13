# o017-v9-absolute: v9's projection in absolute times, both codes, strong and weak (PROJECTED, network ASSUMED; O-002 open)

**Why.** Orch, 12:17 UTC, item 5: the at-scale figure for the report is redrawn from absolute numbers, as `o017-v8c-absolute` was for
v8c.

**Method.** `proj_abs.py` executes the registered `o017-layout-projection-v9/v9proj.py` unchanged, with its outputs redirected, and
exports for every $p$:
- each code's time per step and its parts (compute, latency, bandwidth);
- $\Delta t$ (ours 0.283915126, pimpleFoam 0.2);
- the time per unit simulated time, $T_\mathrm{step}/\Delta t$;
- cells per rank and the dominant term.

**Check:** $R$ recomputed from these numbers equals v9's registered rows bit for bit (`reproduces_v9_exactly: true`).

**Tables:** `proj_abs.md`; data `proj_abs.json`.

**Reading** (ours' projected step):
- **Strong:**
  - compute-bound at $10^3$–$3\cdot10^3$;
  - at $10^4$, bandwidth (30 ms) is nearly equal to compute (33 ms);
  - bandwidth-bound at $3\cdot10^4$–$10^5$;
  - latency-bound at $3\cdot10^5$–$10^6$: 7.3 ms of latency in a 10.8 ms step at $10^6$.

  pimpleFoam is latency-bound from $10^5$ (26–30 ms of latency per step). That is why the strong ratio recovers from 4.3 to 4.8 at
  $10^6$.
- **Weak:** ours' step is 139.7–142.0 ms at every $p$ (compute 87.2, bandwidth 46.5, latency 5.9–8.2); pimpleFoam's is 1051–1063 ms.
  The ratio is flat at 10.6–10.7.
- **Next bottleneck for ours at scale:** the network. Bandwidth at $10^3$–$10^5$ (halos and multigrid messages), then latency at
  $\ge 3\cdot10^5$ (message count per step).

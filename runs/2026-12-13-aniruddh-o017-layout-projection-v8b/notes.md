# Run: o017-layout-projection-v8b (v8 direct with the multigrid's measured latency exposure)

**Why** (orch, 2026-12-13 01:26 UTC):
- v8 applied the FFT solver's latency exposure (1.596, v2) to ours' multigrid layout.
- Multigrid sends many small sequential messages, so its exposure can differ.
- The strong points from $10^5$ up (and weak at $10^6$) were labelled "pending mg latency exposure" until it was measured.

**Inputs:**
- v8 exactly (`o017-layout-projection-v8`): ours 'direct', calibrated on the multigrid runs of `o017-v8-calib-lab-12900k-4` with cost
  factor 1, in mixed and FP64. pimpleFoam's calibration and exposure (0.989), the network (ASSUMED) and the model are unchanged.
- **Only ours' latency exposure changes.** It is now the multigrid's own, from interleaved pairs at np 4:
  - lab-4: 1.137 (stock, 20 µs), 1.165 (stock, 100 µs), 1.098 (x16, 100 µs) (`o017-mg-exposure-lab-12900k-4`);
  - d1: 1.084 (stock, 20 µs), 1.033 (x16, 20 µs) (`o017-mg-exposure-lab-12900k`).
- **Primary: 1.137**, the larger stock value at 20 µs. The model's other exposures are also at 20 µs, and the strong points at
  $\ge 10^5$ have stock-sized blocks or smaller.
- Sensitivity rows: 1.084 (the other machine), 1.224 (the largest single stock round), 2.0 (stress), and v8 as published (1.596).
- `proj.py` reproduces v8's direct rows exactly when given 1.596 (last rows of `proj.md`).

**Result** (`proj.md`, pimpleFoam / ours, PROJECTED, network ASSUMED; ranks $10^3$, $3\cdot10^3$, $10^4$, $3\cdot10^4$, $10^5$,
$3\cdot10^5$, $10^6$):

| row | weak | strong |
|---|---|---|
| **v8b direct, mixed (exposure 1.137)** | **1.36–1.37, flat** | 1.41 / 1.37 / **0.96** / 1.00 / 1.01 / 1.33 / 1.80 |
| v8b direct, FP64 | 1.08–1.09, flat | 1.10 / 1.09 / 0.86 / 0.91 / 0.97 / 1.30 / 1.78 |
| sens.: exposure 1.084 (mixed) | 1.36–1.37 | … / 1.02 / 1.34 / 1.83 |
| sens.: exposure 1.224 (mixed) | 1.36–1.37 | … / 1.00 / 1.30 / 1.74 |
| sens.: exposure 2.0 (mixed) | 1.35 | 1.41 / 1.37 / 0.94 / 0.96 / 0.91 / 1.10 / 1.34 |
| v8 as published, exposure 1.596 (mixed) | 1.35–1.36 | 1.41 / 1.37 / 0.95 / 0.98 / 0.96 / 1.20 / 1.52 |

- Latency's share of ours' projected step (mixed, strong): 0.14 at $10^5$, 0.27 at $3\cdot10^5$, 0.44 at $10^6$. That is why only
  those points move.

**Reading:**
- **The pending label comes off.**
  - **Weak scaling** is flat at 1.36–1.37 (mixed) and 1.08–1.09 (FP64) out to $10^6$ cores. It is insensitive to the exposure:
    still 1.35 at 2.0.
  - **Strong scaling:**
    - parity at $10^5$ (1.01, from v8's 0.96);
    - at or above parity from $3\cdot10^4$ (1.00) onwards: 1.33 at $3\cdot10^5$ and 1.80 at $10^6$;
    - the dip at $10^4$ (0.96) is compute-bound, so the exposure does not move it. It is calibrated on 4x1x1 blocks with 15–30-cell
      $x$ rows (the block-shape follow-up).
- **v8's 1.596 was conservative for ours.** That value was itself inflated by drift between sequential runs: interleaved, the FFT
  exposure is 0.64–0.87 on two machines and two builds. pimpleFoam's 0.989 is robust to that drift (its injected delay is 177 % of
  its step).

**Caveats:**
- PROJECTED; network ASSUMED.
- The exposure is measured on one node (shared-memory MPI, 4 ranks) with injected delays of 20–100 µs, and applied to a 2 µs
  inter-node latency. This is the same extrapolation as every exposure in the model.
- Calibrated on one desktop model.

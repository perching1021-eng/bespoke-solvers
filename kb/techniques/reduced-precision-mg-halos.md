# 16-bit payloads for the multigrid correction halos

- **Category:** 5 (communication), 4 (precision)
- **Kind:** technique
- **Evidence level:** claimed (mixed-precision multigrid surveys: arXiv 2007.07539, arXiv 2412.19322); counts derived (A-037)
- **Novelty:** recent
- **Status:** idea
- **Predicted gain for channel395:** the FP32 correction hierarchy's halos (A-016 mixed mode) sent as FP16 or BF16, unpacked to FP32 on receipt.
  **−45 % multigrid halo bytes, −33 % network bytes per step** at every $p$. Messages and synchronisations are unchanged
  (`a037-comm-counts-v9`).

## Idea
Mixed mode already solves for each cycle's correction in FP32 on every level, with the FP64 residual on the finest. Narrowing only the
**message payload** to 16 bits, with computation still FP32, halves those bytes. The ghost values then carry about 3 decimal digits
(FP16) or 2 (BF16). The correction only has to reduce the residual by about 0.12 per cycle, so a ghost error of order $10^{-3}$ relative
may be tolerable. The finest FP64 residual exchange stays FP64.

## When it applies (preconditions)
- The defect-correction structure: the FP64 outer residual corrects whatever the correction cycles got wrong, as long as each cycle still contracts.
- Bytes matter: v9's bandwidth range ($10^3$–$10^5$; multigrid bytes are 34.5 of 140 ms per step at weak $10^3$ in the ASSUMED network). At $\ge 3\cdot10^5$ the step is message-bound, and this removes nothing there.

## Expected gain and why
- **Bound:** bytes only.
- **Before → after per step** (network MB): strong $10^6$ 0.80 → 0.54; weak $10^6$ 12.1 → 8.1.
- Zero messages or rounds removed, so it ranks low under the A-037 rule (messages and syncs at $3\cdot10^5$–$10^6$). It is the best pure-bytes lever after node-aware placement.

## Costs and risks
- **FP16 range:** corrections on coarse levels can be large or tiny, so FP16 needs a per-message scale (send max, then scaled values). BF16 has FP32's range but 8 bits of mantissa.
- **Convergence per cycle may drop.** This is measurable directly: residual reduction per cycle.
- **Accuracy gates:** the FP64 residual protects the solution, but with fixed cycles a weaker contraction leaves more error. Gate run needed (ADR-0003).
- **Portability:** `_Float16` / `__bf16` support varies by compiler. Pack and unpack in plain integer bit operations to stay portable (CLAUDE.md rule 10).

## Where seen
| Code | Where | Notes |
|---|---|---|
| mixed-precision multigrid literature | FP16 smoothing / correction with FP64 refinement | up to 2.5× claimed in surveys (GPU) |
| our [reduced-precision-transpose](reduced-precision-transpose.md) | FP32 all-to-all payloads | the FFT-era analogue |

## How to measure it in our code
- Residual per cycle (`mg_tol` > 0 diagnostic run) with 32- vs 16-bit payloads.
- `--mpicount` bytes per step.
- The accuracy gates if the contraction holds.

## Used in our solvers
Mixed mode (A-016): FP32 correction cycles. 16-bit payloads are not used.

## References
- A. Abdelfattah et al., "A survey of numerical methods utilizing mixed precision arithmetic", arXiv 2007.07539. https://arxiv.org/pdf/2007.07539.pdf
- Mixed-precision survey, arXiv 2412.19322. https://arxiv.org/pdf/2412.19322

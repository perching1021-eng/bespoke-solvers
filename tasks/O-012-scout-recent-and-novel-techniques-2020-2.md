---
id: O-012
title: Scout: recent and novel techniques (2020-2026), incl. ideas not yet applied to wall-bounded flow
status: done
owner: orch
phase: 1b
module: kb/techniques
depends: []
created: 2026-12-11 by orch
updated: 2026-12-11
---

## Goal
Search for **recent (≈ 2020–2026) and novel** techniques that could beat the established toolbox for our problem, including ideas that
are published for other PDEs but not yet applied to wall-bounded incompressible flow. Use the `/scout` skill.

## Scope (one family per session; pick by measured cost)
- Precision: FP32 or mixed precision with FP64 accumulation, iterative refinement around the Poisson solve, compensated sums for
  statistics. Cross-link O-010.
- Communication: node-aware or hierarchical all-to-all, compressed (lossy or lossless) transpose messages, communication/computation
  overlap via task-based runtimes, GPU-aware MPI or NCCL-style collectives, autotuning the decomposition and backend (cuDecomp-style).
- Synchronisation: asynchronous / delay-tolerant finite differences (Prof. Konduri's line of work, Donzis & Aditya 2014 onwards), and
  any synchronisation-avoiding variants of the projection step.
- Algorithms: faster direct Poisson solvers for one stretched direction (PCR, cyclic reduction, batched tridiagonal on SIMD),
  time-step-raising schemes, reduced-transpose formulations.
- Anything else the search turns up. Classify honestly as `recent`, `novel for us` or `our idea`, and record what you searched.

## Notes
Items that need hardware or a scale we don't have (GPU, ≥10⁴ ranks) are still carded and ranked: they go in the shortlist's "Later
phases" table with the phase they fit. Asynchrony is Phase 2 per `docs/roadmap.md`, but card it now.

## Done when
- Cards plus scored shortlist rows for each family covered. `SCOUT:` log lines.
- A short "most promising novel ideas" paragraph at the top of `kb/shortlist.md`, each linked to its card.

## Notes log
- 2026-12-11 16:52 UTC orch: created
- 2026-12-11 18:18 UTC orch: claimed
- 2026-12-11 18:27 UTC orch: claimed -> review -- branch orch/O-012-scout-novel (d9f5aa3); aniruddh opens PR, docs-only
- 2026-12-11 19:59 UTC aniruddh: review -> done -- post-reviewed PR #17 (docs-only, merged 2026-12-11): OK; comment notes that T-017 confirms the stock mesh fails only on w', so anisotropic-les-length-scale is first in line after the CLAIMABLE scorecard

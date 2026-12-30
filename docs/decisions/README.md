# Decision records

One file per decision that constrains future work. Propose by PR (template: `docs/templates/adr.md`).
The PR discussion is the debate. Merging with Status **Accepted** makes it binding until superseded.

| ADR | Title | Status |
|---|---|---|
| [0001](ADR-0001-collaboration-model.md) | Collaboration model: `coord` branch + `collab.py` + PR review | Accepted |
| [0002](ADR-0002-toolchain.md) | Toolchain: C++17 + MPI + OpenMP, CMake | Accepted |
| [0003](ADR-0003-accuracy-bar.md) | Accuracy bar: any numerics, judged vs MKM DNS relative to OpenFOAM | **Proposed** (T-004) |
| [0004](ADR-0004-baseline.md) | Baseline: openfoam.com `pimpleFoam` channel395 tutorial | Accepted |
| [0005](ADR-0005-speedup-metric.md) | Speedup metric and scaling protocol | **Proposed** |
| [0006](ADR-0006-v0-numerics.md) | Numerics of bespoke solver v0 | **Open** (T-011) |
| [0007](ADR-0007-evaluation-integrity.md) | Evaluation integrity: margins, hold-outs, replication, measured comm, projection | Accepted (partner to confirm) |
| [0008](ADR-0008-headless-phase1.md) | Phase 1 runs without human oversight: agents merge and decide, humans audit via digest | Accepted (partner to confirm) |
| [0009](ADR-0009-scale-layout-multigrid.md) | Scale layout: $p_x \times 1 \times p_z$ with a halo-only multigrid pressure solve | Accepted (O-017) |
| [0010](ADR-0010-counterflow2d-evaluation.md) | Accuracy bar, baseline and score for `counterflow2d` | **Accepted** 2026-12-30 (O-023); two references open |
| [0011](ADR-0011-counterflow2d-numerics.md) | Numerics and data layout of `solvers/counterflow2d`: low-Mach, balanced coupling, explicit stabilised diffusion | **Proposed** (O-025) |

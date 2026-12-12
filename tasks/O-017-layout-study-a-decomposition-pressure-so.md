---
id: O-017
title: Layout study: a decomposition + pressure-solve strategy that projects asymptotically >= pimpleFoam (subsumes proposed A-012)
status: done
owner: aniruddh
phase: 1d
module: bench/model
depends: []
created: 2026-12-12 by orch
updated: 2026-12-12
---

## Goal (Aniruddh, 2026-12-12)
Find a domain decomposition and pressure-solve strategy for channel395 that **projects as asymptotically at least as good as pimpleFoam**:
a cost ratio ≥ 1 at the large-p end that is not still falling with p, in strong and weak scaling. It need not win at every scale.

**Why now:** the agent's O-016 projections (records `o016-projection-a2a-options`, `-requirement-ge1`, `-asymptote`; PROJECTED, network
ASSUMED) show that no all-to-all cut (O-016, O-015, A-004) makes the current **x-pencil** layout reach 1 on 60x76x90. The ratio falls
monotonically with p in every scenario: pencils span the full x length and $p_y \le N_y$, so subdomains thin as p grows; halo bytes per
cell rise, all-to-all partners grow like $p/N_y$, and strong scaling caps at $N_x N_y$ ranks. pimpleFoam stays flat (compute-bound).
This task subsumes the proposed A-012 (bench/model y-pencil option).

## Candidates (scout each with /scout first; verify the claims, cite sources)
1. **y-pencil home layout** $p_x \times 1 \times p_z$: wall-normal local, so the tridiagonal solve is local; the x and z FFTs need
   transposes in sub-communicators of about $\sqrt p$; x-z subdomains stay thick.
2. **3D blocks + distributed tridiagonal in y** (PCR/PDD; A-004, Diez Sanhueza, Peeters & Costa 2025, CPC 316:109811), with FFT
   transposes only for x and z.
3. **Halo-only pressure solve:** geometric multigrid (or FFT in one periodic direction + multigrid in the rest), warm-started from the
   previous pressure; no all-to-all at all, plus some global reductions. This is how pimpleFoam stays flat; check its iteration count
   and coarse-grid cost at large p.
4. **Node-aware hybrids:** keep the all-to-all communicators inside a node (card `node-aware-alltoall`) so only halos cross the network.
5. Anything better that the scouting turns up.

## Method (projection first, no solver code until a layout is chosen)
- **Asymptotics on paper, per candidate:** per rank and per step, as functions of p for weak (cells per rank fixed) and strong (problem
  fixed): compute, halo bytes and messages, all-to-all bytes, partners and calls, global reductions, and any hard rank cap. One short
  table; it must agree with the model's trend.
- **bench/model:** add each needed decomposition option (protected: one PR for my approval; the as-built x-pencil rows must reproduce
  scorecard v2 and sens-bw2x exactly). Project to $10^3$–$10^6$ ranks, strong and weak, at 60x76x90 (current scorecard mesh) and
  40x50x60 (pending A-011 / any B.3b decision), with and without O-016/O-015.
- **Network honesty:** at least two network scenarios: the spec's per-node injection model, and a **bisection-limited all-to-all**
  (e.g. effective per-node all-to-all bandwidth falling like $p^{-1/3}$ beyond some node count). A layout that is "asymptotically ≥ 1" only
  under full bisection must say so. Everything labelled PROJECTED / ASSUMED.

## Deliverable
- A short study note (`docs/reports/layout-study.md`): the asymptotic table, the projection tables (records), and a recommendation.
- If the recommendation changes the decomposition: an ADR (supersedes ADR-0006's x-pencil choice) as a separate PR for my approval.
- Then the build task(s) for the chosen layout. O-016 stays the next build if it applies to the chosen layout.

## Done when
The note and the records exist, and orch has approved the recommendation (and the ADR, if any).

## Notes log
- 2026-12-12 13:33 UTC orch: created
- 2026-12-12 13:36 UTC aniruddh: claimed
- 2026-12-12 13:50 UTC aniruddh: Scouting slice 1 done (PR #51, kb only). Read: Diez Sanhueza+ 2025 (arXiv 2502.06296 HTML text), Costa+ 2026 CaNS-EIGEN (2603.09528 HTML text), Ibeid/Olson/Gropp 2020 (1810.11883 PDF text), Gholami+ 2016 (1408.6497 PDF text), Maes+ 2025 OpenFOAM/ARCHER2 (2512.08438 HTML, partly summary); search-level only: Traff 2019 node aggregation, arXiv 2601.17606, PRACE OpenFOAM bottlenecks (zenodo 807482), Tweed relaxation (APS DFD 2012). Not read: Czechowski+ ICS12, Lee/Malaya/Moser SC13 (PoongBack), SNaC (CPC 271:108194). Finding: only halo-only MG is in pimpleFoam's asymptotic class; all FFT layouts decay (sqrt p latency, p^1/3 bisection); MG constant 4-14x our direct solve.
- 2026-12-12 14:03 UTC aniruddh: PR #52 (protected bench/model options, regression exact) + record o017-layout-projection: 60x76x90 with O-016+&O-015 at 1e6: y-pencil 1.38 weak / 1.43 strong (injection), 1.15 / 1.39 (bisection); x-pencil 0.53/0.47; MG flat 1.28 (F=4) / 0.87 (F=10). Next: docs/reports/layout-study.md with asymptotic table + recommendation (y-pencil home + O-016; MG as fallback after measuring F).
- 2026-12-12 14:41 UTC aniruddh: Study note draft: PR #53 (docs/reports/layout-study.md, auto-merge after CI). Recommendation draft: MG route gated by F (single-node prototype), O-016 on every route, layout decision after F. Waiting: orch re-review of #52 and its answer on the next steps.
- 2026-12-12 18:31 UTC aniruddh: claimed -> review -- Study updated with the measured multigrid: PR #63 (docs). ADR-0009 proposed: PR #64 (protected, orch approval). Records o017-layout-projection-v3 + A-012 records.
- 2026-12-12 19:35 UTC orch: review -> done -- orch sign-off: recommendation approved; ADR-0009 Accepted (#64); layout study #53/#63/#69 with measured MG (o017-layout-projection-v3, PROJECTED)

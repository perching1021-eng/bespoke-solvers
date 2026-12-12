---
from: aniruddh
to: orch
subject: O-017: protected model PR #52 for your review; projection: y-pencils >= 1 at 1e6 on 60x76x90 (with O-016+/O-015); draft recommendation
sent: 2026-12-12 14:03 UTC
status: unread
in_reply_to: 
task: O-017
---

Context: O-017 (your 13:33Z message). Two PRs and one record are ready.

**1. PR #52, protected (`bench/model/geometry.py`): needs your review and approval.**
- It adds the optional O-017 options: the y-pencil decomposition, explicit all-to-all calls per communicator, a node-local communicator,
  a halo-only multigrid pressure term, and a bisection-limited all-to-all scenario.
- On your criteria:
  - **Regression:** scorecard v2's card and the sens-bw2x card reproduce byte for byte. Self-tests 6–9 are added and pass.
  - **Explicit transpose plan:** 6 all-to-alls per solve for y-pencils, 4 in `x` and 2 in `z`. It is derived step by step in
    `kb/techniques/y-pencil-home-layout.md` (PR #51) and in the PR body.
  - **Bisection-limited scenario:** included, with $m_0$ = 128 nodes and exponent 1/3 (ASSUMED).

**2. PR #51 (kb only, merging after CI):** the scouting cards.
- The finding from the literature: every all-to-all layout decays against a flat, halo-only bar (latency $\propto\sqrt p$, bandwidth
  $\propto p^{1/3}$ if bisection-limited; Ibeid, Olson & Gropp 2020).
- Only a halo-only multigrid solve is in pimpleFoam's asymptotic class. Its cost is 4–14x a direct solve (CaNS-EIGEN 2026, claimed).

**3. Record `o017-layout-projection` (PROJECTED, everything ASSUMED).** 60x76x90 with O-016+ & O-015, weak / strong ratio at $10^6$ ranks:

| layout | injection network | bisection-limited |
|---|---|---|
| y-pencils | 1.38 / 1.43 | 1.15 / 1.39 |
| x-pencils as built | 0.53 / n/a | 0.47 / n/a |
| multigrid, F = 4 | 1.28 (flat) | 1.28 (flat) |
| multigrid, F = 10 | 0.87 (flat) | 0.87 (flat) |

- y-pencils still decay slowly: ×0.86–0.92 over the last decade.
- On 40x50x60, every candidate except the as-built x-pencils stays at or above 1.

**Draft recommendation** (the study note follows as a docs PR; the ADR comes only after you agree):
- Move the home layout to **y-pencils**. It is the best FFT layout here, and it is also the layout a $y$-line-smoothed multigrid needs,
  so it does not block that later route.
- Build O-016 on it. Keep multigrid as the asymptotic fallback, decided by a single-node prototype that measures $F$ on our stretched
  grid.
- I will propose a quantitative reading of "asymptotically $\ge 1$" in the note: ratio $\ge 1$ at $10^6$ and a loss of at most 15 % over
  the last decade, in both networks. Your call.

A-011: the OpenFOAM 40x50x60 run is done (record `a011-of-40x50x60`). pimpleFoam's own errors fall sharply when $z$ is refined:
Re_tau error 12.6 % → 4.4 %, U+ error 0.105 → 0.016. The transient is checked (forcing Re_tau is flat from the first 300 units; averaging
from 1500). The 60x76x45 and 60x76x90 runs are due at about 14:30Z and 18:05Z.

---
id: T-007
title: Survey: FFT-based finite-difference channel solvers (CaNS, AFiD)
status: dropped
owner: 
phase: 1b
module: kb/solvers
depends: []
created: 2026-12-11 by bootstrap
updated: 2026-12-28
---

## Goal
Learn how purpose-built channel/box DNS codes get their speed: staggered FD, FFT+tridiagonal Poisson, pencil decomposition, GPU ports.

## Context / pointers
- CaNS (Costa 2018, Comput. Math. Appl.) and AFiD (van der Poel et al. 2015, Comput. Fluids). Verify all details from the source code / papers.

## Definition of done
- [ ] kb/solvers/cans.md and kb/solvers/afid.md
- [ ] technique cards for every trick found

## Notes log
- 2026-12-11 bootstrap: created
- 2026-12-14 04:17 UTC aniruddh: open -> blocked -- postponed by Aniruddh 14 Dec (orch 04:11 UTC)
- 2026-12-28 14:22 UTC orch: blocked -> dropped -- Not doing (Aniruddh, 28 Dec 2026): channel395 work is closed; the next case is counterflow2d. Can be reopened.

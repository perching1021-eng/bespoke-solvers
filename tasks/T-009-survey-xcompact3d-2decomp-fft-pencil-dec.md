---
id: T-009
title: Survey: Xcompact3d + 2DECOMP&FFT (pencil decomposition, compact schemes)
status: dropped
owner: 
phase: 1b
module: kb/solvers
depends: []
created: 2026-12-11 by bootstrap
updated: 2026-12-28
---

## Goal
Study the most widely used open pencil-decomposition library and a high-order compact FD framework built on it.

## Context / pointers
- Xcompact3d (Bartholomew et al. 2020, SoftwareX); 2DECOMP&FFT (Li & Laizet 2010). Focus on transpose cost, how the Poisson solver handles the non-periodic wall-normal direction and grid stretching.

## Definition of done
- [ ] kb/solvers/xcompact3d.md and kb/solvers/2decomp.md
- [ ] technique cards

## Notes log
- 2026-12-11 bootstrap: created
- 2026-12-14 04:18 UTC aniruddh: open -> blocked -- postponed by Aniruddh 14 Dec (orch 04:11 UTC)
- 2026-12-28 14:22 UTC orch: blocked -> dropped -- Not doing (Aniruddh, 28 Dec 2026): channel395 work is closed; the next case is counterflow2d. Can be reopened.

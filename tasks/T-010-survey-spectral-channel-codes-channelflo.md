---
id: T-010
title: Survey: spectral channel codes (channelflow, Lee-Moser style) and when spectral wins
status: dropped
owner: 
phase: 1b
module: kb/solvers
depends: []
created: 2026-12-11 by bootstrap
updated: 2026-12-28
---

## Goal
Understand Fourier-Chebyshev / Fourier-B-spline approaches for channel flow, their cost per DOF, accuracy per DOF and scaling limits (all-to-all transposes).

## Context / pointers
- channelflow.org (Gibson); Kim, Moin & Moser (1987); Lee & Moser (2015) for the Re_tau ~ 5200 run. Verify details from sources.

## Definition of done
- [ ] kb/solvers/channelflow.md + notes on Lee-Moser code
- [ ] a short 'spectral vs FD for our case' comparison in kb/solvers/README.md

## Notes log
- 2026-12-11 bootstrap: created
- 2026-12-14 04:18 UTC aniruddh: open -> blocked -- postponed by Aniruddh 14 Dec (orch 04:11 UTC)
- 2026-12-28 14:22 UTC orch: blocked -> dropped -- Not doing (Aniruddh, 28 Dec 2026): channel395 work is closed; the next case is counterflow2d. Can be reopened.

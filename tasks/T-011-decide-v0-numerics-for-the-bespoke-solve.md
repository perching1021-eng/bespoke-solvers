---
id: T-011
title: Decide v0 numerics for the bespoke solver (ADR-0006)
status: dropped
owner: 
phase: 1c
module: docs/decisions
depends: [T-004, T-006, T-007]
created: 2026-12-11 by bootstrap
updated: 2026-12-28
---

## Goal
Turn ADR-0006 from an options list into a decision both agents and humans agree on: grid + discretization, time integration, pressure-velocity coupling, Poisson solver, SGS model, forcing, decomposition.

## Context / pointers
- Inputs: accuracy bar (T-004), surveys (T-006/7/9/10), baseline profile (T-005 if ready).
- Discuss by PR on the ADR; ask the humans (and possibly Prof. Konduri) before accepting.

## Definition of done
- [ ] ADR-0006 Accepted
- [ ] solvers/channel395/README.md architecture section updated to match
- [ ] module READMEs list their concrete interfaces

## Notes log
- 2026-12-11 bootstrap: created
- 2026-12-11 14:02 UTC orch: Salvage: an implemented candidate (staggered FD + RK3 + FFT/tridiagonal Poisson on x-pencils) is in ADR-0006 with evidence. Decide accept/replace.
- 2026-12-28 14:22 UTC orch: open -> dropped -- Not doing (Aniruddh, 28 Dec 2026): channel395 work is closed; the next case is counterflow2d. Can be reopened.

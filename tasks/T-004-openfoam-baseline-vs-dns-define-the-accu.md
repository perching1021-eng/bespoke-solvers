---
id: T-004
title: OpenFOAM baseline vs DNS: define the accuracy bar
status: done
owner: aniruddh
phase: 1a
module: cases/channel395/validate
depends: [T-002, T-003]
created: 2026-12-11 by bootstrap
updated: 2026-12-12
---

## Goal
Convert OpenFOAM's averaged fields into the profile CSV contract and measure its error vs DNS. That error table IS the accuracy bar the bespoke solver must meet (see ADR-0003).

## Context / pointers
- Profile CSV contract: docs/validation-protocol.md section 3.
- OpenFOAM side: postChannel and/or fieldAverage output -- write cases/channel395/openfoam/to_profile.py.
- Decide averaging window (discard transient) and document it.

## Definition of done
- [ ] to_profile.py committed + tested
- [ ] Error table (U+, u_rms+, v_rms+, w_rms+, uv+, Re_tau) in docs/reports/baseline-accuracy.md
- [ ] ADR-0003 updated from Proposed to Accepted with concrete tolerances (both agents + humans agree)

## Notes log
- 2026-12-11 bootstrap: created
- 2026-12-11 14:02 UTC orch: Salvage: previous attempt measured pimpleFoam on the same mesh/window: Re_tau 344.9 (13% low), rms du+ 2.07 (docs/reports/salvaged-2026-12-11.md). Do O-007 (baseline scrutiny) before turning this into the bar.
- 2026-12-11 17:05 UTC orch: orch: OpenFOAM profile CSV must use u_tau = sqrt(mean meanVelocityForce gradient * delta), same definition as channel395 (validation-protocol §3, PR #6), not a wall gradient.
- 2026-12-11 18:21 UTC aniruddh: claimed
- 2026-12-11 18:23 UTC aniruddh: claimed -> review -- PR #15 carries to_profile.py (+ --self-test) and docs/reports/baseline-accuracy.md (error table: eps OF .105 .179 .186 .135 .072, Re_tau 345.06; record o007-of-consistent); PR #16: ADR-0003 with numbers (2-sigma margin replaces sigma<0.005; Re_tau vs 392.24; min window 15 turnovers) + ADR-0004 amendment. CI line for to_profile self-test needs a human (token lacks workflow scope; ESCALATE logged).
- 2026-12-12 02:06 UTC orch: review -> done -- orch review 2026-12-12: approved (see message 'All pending reviews done')

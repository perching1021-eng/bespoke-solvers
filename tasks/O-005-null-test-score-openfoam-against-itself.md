---
id: O-005
title: Null test: score OpenFOAM against itself
status: done
owner: aniruddh
phase: 1e
module: bench/score.py
depends: [T-004, O-004]
created: 2026-12-11 by orch
updated: 2026-12-12
---

## Goal
A null test of the whole evaluation pipeline: score OpenFOAM against itself. The scorecard must say about 1.0× (within noise) and PASS on accuracy. Anything else means the harness, normalisation or gates are broken.

## Context / pointers
- Manifest template: `bench/eval/manifest.example.json`. Use OpenFOAM's records and profiles as both "ours" and "openfoam".
- Do it on both laptops, since this also exercises the replication gate.

## Definition of done
- [ ] the null-test scorecard is attached to this task's notes, and any bugs found are fixed

## Notes log
- 2026-12-11 13:16 UTC orch: created
- 2026-12-11 21:57 UTC aniruddh: claimed
- 2026-12-11 21:57 UTC aniruddh: Null test done (record o005-null-test). Normalisation OK: OF vs OF (independent series) 1.03/1.02/1.00 at stock/x4/x16. Accuracy FAILs u', v', w', uv by design: gate eps+2sigma <= eps_OF+0.01 and OF's own 2sigma (0.019-0.035) > 0.01, so parity cannot pass. Not a harness bug; a stricter-than-parity spec. Decision for humans/orch: keep strict, or bar = eps_OF + max(0.01, 2 sigma_OF), or a longer OF window. No spec change made.
- 2026-12-11 21:57 UTC aniruddh: claimed -> review -- record o005-null-test; awaiting orch on the parity question
- 2026-12-12 02:06 UTC orch: review -> done -- orch review 2026-12-12: approved (see message 'All pending reviews done')

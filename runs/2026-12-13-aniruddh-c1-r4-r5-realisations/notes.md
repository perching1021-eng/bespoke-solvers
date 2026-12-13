# C1 (40×50×48 → 60×76×72): two more independent realisations, R4 and R5 (B.1 and B.3b only)

**Question.** Does C1's B.3b(a) $u'^+$ result (2 of 3 realisations pass; R3 = `a042-fused-reductions-gates` fails) hold over more realisations?
This is a run record only: no card, no spec change, and no change to the headline wording without Aniruddh / orch.

**Recipe.** R2's recipe (`a037-conf.inc` of `a036-c1-confirmation-noise029`), unchanged apart from `run.noise` (R4 0.31 on d1, job 386; R5 0.28 on lab-4,
job 387; each drawn once, before any result) and the binary: main d5b3e50 (R1/R2: the v7 build; R3: the A-042 branch). Differences between these builds
are rounding-level or bitwise (A-034 WALE simd, A-039, A-038), so each run is an independent realisation of the same scheme. Base 40×50×48 and refined
60×76×72, np 4, from laminar, spin-up to t ≥ 5000 in chunks, then a window of 3200 units at the end-of-spin-up dt (R4 base 3494 / refined 2840 units,
R5 3270 / 2926; R1–R3 used the same rule). Config diffs against R2 (checked): `run.noise`, `io.grid` (path; same generator), `run.init` (own spin-up),
`time.steps` / `io.save_every` (the dt-derived window) and the new default-valued keys `poisson.mg_ghost_interp`, `run.node_blocks`, `run.node_size`.

**Evaluation.** `scripts/eval_c1real.py`: eval_a037.py's compare.py calls and manifest without the 590 hold-out (no 590 run exists for R4/R5, so the card's
holdout reads INCOMPLETE by construction and its overall verdict is not used); bench/score.py unchanged. Check: on R3's runs it reproduces R3's
B.3b rows exactly (face +0.0148 / 0.0121, centre +0.0258 / 0.0128).

## Result: B.3b(a) $u'^+$ (change = ε_ref − ε_base / k σ_comb, spec estimator, k = 2)
| | ε base | ε refined | face (judging) | centre (side by side) |
|---|---|---|---|---|
| R1 (selection) | 0.0587 | 0.0749 | +0.0162 / 0.0166 PASS | +0.0217 / 0.0175 FAIL |
| R2 (confirmation) | 0.0540 | 0.0668 | +0.0128 / 0.0522 PASS | +0.0271 / 0.0548 PASS |
| R3 (A-042 gates) | 0.0599 | 0.0747 | +0.0148 / 0.0121 **FAIL** | +0.0258 / 0.0128 FAIL |
| **R4** (noise 0.31, d1) | 0.0606 | 0.0683 | **+0.0077 / 0.0116 PASS** | +0.0226 / 0.0115 FAIL |
| **R5** (noise 0.28, lab-4) | 0.0580 | 0.0598 | **+0.0018 / 0.0136 PASS** | +0.0164 / 0.0141 FAIL |
(ε columns: face statistic.)

- **Face statistic: B.3b passes in 4 of 5 independent realisations (R1, R2, R4, R5 pass; R3 fails).** Every other quantity passes in all five
  ($U^+$ R4 +0.0000 / 0.0057, R5 −0.0021 / 0.0037; $v'^+$, $w'^+$, $-\overline{u'v'}^+$ improve). B.1 passes in R4 and R5 (both statistics).
- **$u'^+$ worsens under refinement in all five:** face pooled **+0.0107**, sd 0.0059, se 0.0026 (n = 5; R1–R3 alone: +0.0146 ± 0.0017).
- **Diagnostic only (no spec change): the between-realisation σ.** sd of ε over the five: base 0.0026, refined 0.0063.
  Per-run tolerance 2√(σ_b² + σ_r²) = 0.0136: R1 and R3 exceed it, R2, R4 and R5 do not. For the mean change, 2√((σ_b² + σ_r²)/5) = 0.0061 < +0.0107:
  the worsening is real at this resolution (the cancellation of `cell-ratio.md`), and the spec's per-run test catches it in 1 of 5 realisations.
- Centre statistic: passes in 1 of 5 (R2), pooled +0.0227 ± 0.0019 (se).
- $\mathrm{Re}_\tau$ base / refined: R4 399.5 / 400.2, R5 400.1 / 399.7 (corrected 15:19 UTC: R4 was first written swapped) (R1 400.9 / 398.3, R2 402.1 / 399.6).

Files: `R4/`, `R5/` (profiles, run.json, restart.txt, log.txt, `eval/` with cards and manifests), `pooled_r1_r5.json` (all five, both statistics),
`job-386.log`, `job-387.log`, `scripts/`.

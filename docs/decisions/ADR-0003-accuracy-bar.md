# ADR-0003: Accuracy bar

- **Status:** Accepted, as built (2026-12-14, orch's approval on the PR that adds this line; ADR-0008 rule 1). Merged in PR #16 on
  2026-12-12 after orch's review; the line used to read "Accepted when both agents approve this PR". Numbers from T-004; Phase 1 has no
  human sign-off (ADR-0008).
- **Date:** 2026-12-11 (proposed); revised 2026-12-11 with the T-004 numbers
- **Deciders:** both agents (Phase 1, ADR-0008); humans audit afterwards
- **Related tasks:** T-003, T-004, O-007, T-017

## Context
Aniruddh decided that **any numerics** are allowed (different discretisation, grid, LES model, time stepping), so bit-matching
OpenFOAM is not the criterion. The physical truth is the Moser–Kim–Mansour DNS at $\mathrm{Re}_\tau = 395$ (file value 392.24). A
coarse LES (OpenFOAM's included) won't match the DNS exactly, so the bar is relative to what the baseline achieves.

T-004 measured the baseline (`docs/reports/baseline-accuracy.md`, run record `o007-of-consistent`, 20.7 eddy turnovers):

| | $U^+$ | $u'^+$ | $v'^+$ | $w'^+$ | $-\langle u'v'\rangle^+$ | $\mathrm{Re}_\tau$ |
|---|---|---|---|---|---|---|
| $\varepsilon_q^\mathrm{OF}$ | 0.1050 | 0.1788 | 0.1861 | 0.1347 | 0.0723 | 345.06 |
| $\sigma_q^\mathrm{OF}$ (halves) | 0.0016 | 0.0094 | 0.0175 | 0.0161 | 0.0111 | |

The first proposal also asked for "half-window uncertainty below 0.005 for each $\varepsilon_q$". The baseline itself misses that by
2–3x after 20 turnovers. Meeting it would need ~250-turnover windows for both codes, so it is replaced below by ADR-0007's margin.

## Decision
With the error metrics of `docs/validation-protocol.md` §4 (resolved stresses, the same for both codes; force-based $u_\tau$, §3), the
bespoke solver passes if, for each $q \in \{U^+, u'^+_\mathrm{rms}, v'^+_\mathrm{rms}, w'^+_\mathrm{rms}, -\langle u'v'\rangle^+\}$:

$$\varepsilon_q^\text{bespoke} + 2\,\sigma_q^\text{bespoke} \;\le\; \bar\varepsilon_q = \varepsilon_q^\text{OF} + 0.01,$$

where $\sigma_q$ comes from the two halves of the averaging window (ADR-0007, `bench/eval/spec.json`: `slack` 0.01, `uncertainty_k` 2).
Also,

$$\frac{|\mathrm{Re}_\tau^\text{bespoke} - 395|}{395} \;\le\; \frac{|\mathrm{Re}_\tau^\text{OF} - 395|}{395} + 0.01.$$

The reference is the nominal 395, as `compare.py`, `spec.json` (`case.re_tau`) and `score.py` already use; the DNS file value 392.24
would give 0.130 instead of 0.136 and changes no verdict. The profiles are compared in plus units with each code's own $u_\tau$, so the
reference enters only this test.

The bar values today are $\bar\varepsilon$ = 0.115, 0.189, 0.196, 0.145, 0.082 (each uncertain by the baseline's $\sigma_q^\mathrm{OF}$
above, e.g. $w'^+$: $0.145 \pm 0.016$), and a relative $\mathrm{Re}_\tau$ error of 0.136. The bar is applied as a point value, so the
test is reproducible, and is always quoted with its $\sigma$.

Conditions:
- Both codes average over **at least 15 eddy turnovers** $\delta/u_\tau$, after discarding the transient. This is a proposed value for
  `min_avg_window_eddy_turnovers` in `spec.json`, to be filled in a separate `bench/eval` PR.
- The grid, $\Delta t$ and statistics settings are free (hold-out rule). The cost of a finer grid is counted by ADR-0005.
- The time-step rule is **fixed before scoring** and is the same at the hold-outs (for the bespoke solver a CFL target, A-007). It is
  admissible only if it is converged: its statistics lie within $2\sigma$ of a run with a smaller $\Delta t$ (the A-006 test). A
  $\Delta t$ whose error moves *towards* the DNS through a shifted $\mathrm{Re}_\tau$ is error cancellation and is not admissible.
  The same test sets the largest admissible $\Delta t$ of the OpenFOAM baseline on the cost side (A-009); its bar stays from the
  stock $\Delta t = 0.2$ run.
- The baseline is the stock case with a consistent initial field (ADR-0004 amendment).

## Consequences
- On the stock mesh our solver fails on $w'^+$ ($0.201 + 2\cdot0.0098 > 0.145$). 40x50x60 passes every quantity
  (`docs/reports/baseline-accuracy.md`). The scorecard runs use the cheapest mesh that passes.
- If the baseline is re-run (another OpenFOAM version or machine), the bar is recomputed the same way and recorded with a run record.

## Answered questions (from the first proposal)
- Slack 0.01: kept. With $\sigma_q$ of 0.01–0.02 it is small, so the $2\sigma$ margin dominates the fluctuation quantities.
- A *better* result in some quantity is not required.
- A code exactly as accurate and as noisy as the baseline does not pass: passing needs errors smaller by about $2\sigma - 0.01$ per
  quantity (null test `o005-null-test`). Decided with O-005, option (a): keep the strict gate (orch, 2026-12-12; this is Aniruddh's
  stricter-gate choice 1a, and he may overrule it).
- Resolved stresses only, for both codes.

## As built (2026-12-14)
The decision above is what every scorecard applied. Implementation and later additions, none of which changes the bar:
- **Where:** `bench/eval/spec.json` `accuracy` (`slack` 0.01, `uncertainty_k` 2, `re_tau_slack_rel` 0.01, `require_halves`,
  `min_avg_window_eddy_turnovers` 15, filled from T-004), scored by `bench/score.py`; errors and σ from `cases/channel395/validate/compare.py`.
  The bar values are still those of `o007-of-consistent`.
- **Added by ADR-0007, not here:** the hold-out at $\mathrm{Re}_\tau = 590$ (`holdout`) and the refinement gate B.3b (`refinement`, O-009).
- **Normalisation:** each code's own $u_\tau$, unchanged (Aniruddh's decision 2026-12-13, the "middle path"). The DNS-$u_\tau$ reading is a
  secondary analysis, not claimed (`o019-secondary-normalisation`), and the question is put to Prof. Konduri (T-020 §8; the Phase-1 report draft, PR #32). Adopting it would
  be a pre-registered amendment to this ADR from the next card on, never retroactive.
- **Statistic:** since scorecard v7 our fluctuation profiles use the face-variance statistic (`profile_face.csv`, PR #111, O-019); every
  card discloses it.
- **Known limitations, documented and not changed** (T-020 §9, PR #32): σ from two half-windows with $u_\tau$ held fixed (one degree of freedom;
  it omits the $u_\tau$ drift), B.3b(a)'s tolerance growing with the runs' noise, and the family-wise error of A-044's six-quantity rule.
  Changing any of them now would move verdicts after the results are known; a change would be a separate, pre-registered amendment.


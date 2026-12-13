# A-036 / scorecard v7 stage 1: the confirmation realisation of C1 (40x50x48), run.noise 0.29: **PASS (every gate)**

**Question.** Does C1 (40x50x48 → refined 60x76x72, 590 on 60x76x72), selected on realisation 1 (`a036-cell-ratio-candidates-lab-12900k-2`),
pass every gate again on an independent realisation? Orch's decision (b1), 2026-12-13 08:49 UTC: one draw, whatever it shows. The
pre-registration (A-036, "Scorecard v7 pre-registration", draft 1) was approved by orch at 09:11 UTC, before any run.

**Setup.**
- Build: main e4ad257 from `a037.bundle`; its `solvers/` tree equals 75d812b (A-036's build), checked in each job. Full ctest 12/12 on
  each machine.
- Recipe: job 352's C1 recipe exactly, plus `--set run.noise=0.29` on every run. `run.noise` is 0.29 in all three `run.json` files.
  - Spin-up from laminar in chunks; t ≥ 5000 (395) / 3000 (590) discarded exactly.
  - Window from the last chunk's dt: 3200 / 2000 units requested.
  - Statistics every 7 steps; np 4 on P-cores 0-3; `run.dims` auto.
- Untimed. One run per machine, in parallel, 09:25-09:42 UTC:
  - base 40x50x48: d1 job 337, `aniruddh-lab-12900k`;
  - refined 60x76x72: lab-2 job 353, `aniruddh-lab-12900k-2`;
  - 590 on 60x76x72: lab-4 job 186, `aniruddh-lab-12900k-4`.
- Evaluation: `eval_a037.py` (= `eval_a036.py` for C1 only) and `eval_a037_secondary.py`, on the laptop (compare.py + score.py only).
  PimpleFoam reference `o007-of-consistent`; the spec is unchanged.

**Verdict (face statistic, own $u_\tau$, the judging combination): PASS.**
- B.1: every quantity passes; window 21.6 eddy turnovers.
- B.3b(a) and (b) pass. Refinement factor 1.5 in every direction; config diff allowed.
- The 590 hold-out passes.
- The other combinations also pass every gate: centre statistic with own $u_\tau$, and both statistics with the DNS $u_\tau$
  (secondary, not claimed).

| | base | refined | 590 |
|---|---|---|---|
| $\mathrm{Re}_\tau$ (own; R1) | 402.1 (400.9) | 399.6 (398.3) | 629.4 (628.3) |
| window, eddy turnovers (R1) | 21.6 (27.2) | 28.4 (21.7) | 26.6 (25.6) |
| window mean Δt | **0.283915** | 0.179433 | 0.101656 |

**Both realisations side by side** (face statistic, own $u_\tau$; R1 = A-036, R2 = this record):

| q | bar | B.1 ε + 2σ, R1 / **R2** | B.3b(a) change / tol, R1 | **R2** | 590 ε + 2σ, R1 / **R2** |
|---|---|---|---|---|---|
| $U^+$ | 0.1150 | 0.0587 / **0.0615** | −0.0074 / 0.0057 | **−0.0070 / 0.0063** | 0.0687 / **0.0701** |
| $u'^+$ | 0.1888 | 0.0711 / **0.1011** | +0.0162 / 0.0166 | **+0.0128 / 0.0522** | 0.0993 / **0.1031** |
| $v'^+$ | 0.1961 | 0.0849 / **0.0988** | −0.0359 / 0.0205 | **−0.0233 / 0.0334** | 0.0532 / **0.0469** |
| $w'^+$ | 0.1447 | 0.0914 / **0.1057** | −0.0134 / 0.0237 | **−0.0135 / 0.0390** | 0.0772 / **0.0859** |
| $-\overline{u'v'}^+$ | 0.0823 | 0.0415 / **0.0440** | −0.0062 / 0.0230 | **−0.0042 / 0.0278** | 0.0387 / **0.0418** |

**Observations.**
- **R2's $u'^+$ refinement tolerance is wide.** It is 0.0522 against R1's 0.0166, because R2's halves disagree more on $u'^+$
  (σ base / refined 0.0235 / 0.0113 against R1's 0.0062 / 0.0055). The change itself, +0.0128, is smaller than R1's +0.0162, and it would also pass R1's tolerance.
- **The binding B.1 quantity is still $w'^+$.** ε + 2σ is 0.1057, against a predicted ~0.09; R1 had 0.0914. It is 0.039 under the bar.
- **$U^+$ refinement moves the same way in both draws.** The refined mesh is better by 0.0070 against R1's 0.0074, with
  $\mathrm{Re}_\tau$ falling 402.1 → 399.6 (R1: 400.9 → 398.3).
- **Against the pre-registered prediction:** P(every gate passes) was ~0.4. It passed. Δt 0.283915 against R1's 0.283754 (+0.06 %).
- Cosmetic: each job's final `run.noise` echo raised a KeyError, because the config keys are flat. The value is in `run.json`.

**What follows (pre-registered).** Scorecard v7 may now time C1. Spec PR #120 gets this record's name, and orch approves and merges it
(SPEC-CHANGE). Then step 0 (picks + mpicount, d1 + lab-4), whose record goes to orch before timing. The card's gates are this record's
runs, and `dt.ours` = 0.283915. No speedup is claimed from this record.

**Files.** `C1-395b/`, `C1-395r/`, `C1-590/` (run.json, profile*.csv, profile_face*.csv, log.txt; restart.bin left on the hosts),
the spin-up chunks and their stdout, the grids, `eval/C1-{face,centre}/card.txt` (score.py cards, gates only), `eval/tables.md` and
`secondary.json`. The scripts are in `scripts/`.

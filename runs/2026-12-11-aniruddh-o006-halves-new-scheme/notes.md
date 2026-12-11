## Question
Does `channel395`'s new output path (profile CSV contract + half-window files, O-006) reproduce the existing analysis, and what
statistical spread $\sigma_q$ do the two halves give over a ~16 eddy-turnover window? (ADR-0007 margin $\varepsilon_q + 2\sigma_q$.)

## Setup
- Binary `834f161fb8` (branch `aniruddh/O-006-runjson-profiles`, clean), mesh 40 x 50 x 30, dt 0.2, WALE, 2 ranks (1 x 2 x 1).
- Initial field: the developed field at t = 4000 from the A-001 new-scheme run (`runs/2026-12-11-aniruddh-a001-new-scheme-dns`:
  OpenFOAM tutorial field + 20000 steps). Then 10000 steps, statistics over all of them (t = 4000-6000, 1000 samples, every 10 steps).
- Halves: t = 4000-5000 and 5000-6000 (500 samples each). `compare.py --halves` uses the full-window $u_\tau$ for both halves.
- Accuracy only. The ms/step in the log is not a measurement (machine not quiet, no pinning).

## Result
| | $U^+$ | $u'^+_\mathrm{rms}$ | $v'^+_\mathrm{rms}$ | $w'^+_\mathrm{rms}$ | $-\langle u'v'\rangle^+$ |
|---|---|---|---|---|---|
| $\varepsilon_q$ vs MKM | 0.0273 | 0.0766 | 0.1522 | 0.2010 | 0.0208 |
| $\sigma_q$ (halves) | 0.0011 | 0.0082 | 0.0029 | 0.0098 | 0.0060 |

$\mathrm{Re}_\tau$ = 390.64 (driving force; DNS 392.24). `tools/profiles.py` on `profiles.dat` of the same run gives 390.6: the two paths agree.
Window 15.6 eddy turnovers ($t\,u_\tau/\delta$). The same run from the dirty pre-commit build gave identical numbers (deterministic on fixed ranks).

## Conclusion
The CSV path works on real turbulence and agrees with the salvaged analysis. Over ~16 turnovers $\sigma_q$ is 4-40x smaller than $\varepsilon_q$,
so the margin $2\sigma_q$ is not what limits the accuracy gate here; the large $v'$, $w'$ errors are the LES resolution (resolved rms only).
Caveat: $\sigma$ from one pair of halves is itself a noisy estimate (one degree of freedom); the urms/uv values are close to their $\varepsilon$ scale.
No accuracy claim against OpenFOAM: its bar (T-004) does not exist yet.

## Next
T-004 (OpenFOAM error table, same $u_\tau$ definition), then the scorecard. Replicas (different ranks/seeds) would test $\sigma$ itself.

# O-025: are the elements conserved? GRI, 200x80, full 0.5 s

**Question.** ADR-0011 neither limits nor clips negative mass fractions. Aniruddh accepted that on 2026-12-28 only if the measured element totals are clean. Limit, set by orch before the measurement:
for each of C, H, O and N, |change of the total in the domain minus the net amount that crossed the boundaries| / mass of all gas in the domain below 0.2 % at every step.

Code: branch `aniruddh/O-025-elements`, 8bad8233 (PR #232), `elements = 1`; otherwise `config/one-reaction.ini` + `config/gri.ini` with `nx=200 ny=80`. 4 ranks on host6, shared: no timing. 3367 steps, all checked.
The boundary flux is accumulated through the same RKL2 stages as the scalars, so it is exactly what the scheme let in. The errors of the elements add up to the mass error to round-off (tested).

| | C | H | O | N | all gas |
|---|---|---|---|---|---|
| largest over all steps | -2.1e-4 | -7.0e-5 | -6.2e-5 | **-1.74e-3** | 1.70e-3 |
| at [s] | 0.0019 | 0.0019 | 0.0009 | 0.00005 | 0.00005 |
| at 0.5 s | -8.9e-5 | -3.0e-5 | -2.5e-6 | 1.2e-4 | below 2e-6 |

**All four pass.** N is close to the limit (0.17 % against 0.2 %). That is the known mass error of the abrupt start, in a domain that is nearly pure N2 then; it is not made by negative mass fractions.
In the steps printed (every tenth), N is still off by 6.7e-4 at 4.7 ms, while gas comes in through the outlets; after 13 ms no element is off by more than 2.0e-4. At the end C, H and O are slightly low and N is high by the same amount, so the mass error itself is near zero.

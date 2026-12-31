# O-023: hold-out with one reaction, frozen solver 08a2fbcc: passes

- **Case:** `counterFlowFlame2D`, one reaction, both inlets at 0.2 m/s instead of 0.1. Everything else in our solver as frozen; only the inlet speeds and the output folder were changed.
- **Run:** ours on 400x160, 4 ranks, once, 30 December 2026, 23:31 to 23:54 UTC. It is the first and only run of our solver on this case. **Accuracy only, no timing** (other jobs ran on the same cores).
- **Order:** the reference and its u were declared final in the log at 23:31 UTC, before our run started, with a checksum over references and u (6b330c30755a66b6). The scoring used the same ones; the checksum is unchanged.
- **Result: all 40 entries pass** (10 quantities at 0.1, 0.2, 0.3 and 0.5 s).

| | 0.1 s | 0.2 s | 0.3 s | 0.5 s |
|---|---|---|---|---|
| reference on 400x160, maxCo | 0.0125 | 0.025 | 0.025 | 0.05 |
| our largest field error | 4.2e-4 (CO2, H2O) | 4.9e-4 (CO2, H2O) | 5.0e-4 (CO2, H2O) | 4.7e-4 (CO2, H2O) |
| our error in heat release | 9.1e-4 | 9.6e-4 | 9.5e-4 | 9.5e-4 |
| our error in peak T | 8.3e-5 | 2.5e-4 | 2.5e-4 | 2.6e-4 |
| largest share of the bar, ours + u | 60 % (heat) | 56 % (heat) | 53 % (heat) | 52 % (heat) |
| largest u as a share of its limit | 83 % (heat) | 78 % (CH4) | 69 % (heat) | 68 % (heat) |

- Mass error of our run 0.097 %, largest error of an element 0.080 % (N). Limit 0.2 %.
- Reference runs: asymmetry of T at most 0.65 K (limit 1 K), largest velocities within 1 % of the partner run (limit 5 %).
- **OpenFOAM's first time step** (1e-6 against 1e-7 s, a pair of its own at 0.2 m/s) changes the reference by at most 2.0e-4 in a field at 0.1 s and 7.8e-5 later. That is below a tenth of the limit of u everywhere, so by the rule it is printed and not added. At 0.1 m/s the same change is 3.6e-3 at 0.1 s (record `o022-first-time-step`).
- **Correction, 31 December, 02:49 UTC. That small change was luck; at 0.1 s u is too small here.** The next pair, 1e-7 against 1e-8 s, came after the scoring and changes the reference at 0.1 s by 3.6e-3 in CO2 and H2O and 3.2e-3 in T, 18 times as much. An earlier version of this page said that at twice the speed the flame has forgotten its start by 0.1 s. That is wrong. At 0.2 s it has: 7e-5 (largest: Ux, 1e-4).
  The outlets switch between outflow and inflow several times from 10 to 16 ms, at different times in the two runs.
  With this change in u as well, CH4 (u 2.1e-3, limit 1.9e-3) and heat release (u and limit both 2.5e-3, just over) at 0.1 s are INCOMPLETE. O2, CO2 and H2O are within 3 % of their limits; the direct change from 1e-6 to 1e-8 s decides, evaluated after the timing. So 35 to 38 of 40 pass. None would be a miss; the closest is ours + u at 68 % of the bar (heat). From 0.2 s on nothing changes. The result above is by the rule as it stood when our run was scored. Since 31 December, 04:24 UTC, the larger change counts (orch, #274). `raw/with-1e-8.txt`.

## What this does not show
- u is mostly larger than our own error. The numbers say that we are close to the reference, not how close to the truth.
- One reaction stays NOT CLAIMABLE: at 0.1 m/s it missed two gates on 800x320 (record `scored-accuracy-08a2fbcc`). This record does not change that.
- The hold-out with GRI is still to come, after the timing.

## Time step of the reference
maxCo 0.1 and 0.2 are unstable at 0.2 m/s on 400x160 (false velocities). 0.05 and 0.025 agree at 10 ms with the chemistry off (`raw/step0-to-10ms.txt`). `raw/hold1.sh` holds all runs, `raw/acc-hold-one.sh` the evaluation.

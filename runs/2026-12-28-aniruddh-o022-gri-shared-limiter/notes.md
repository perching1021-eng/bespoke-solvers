# O-022: the GRI tutorial's shared limiter, settled flame, 100x40 and 200x80

OpenFOAM v2606, balanced build, tight linear solvers. Accuracy only, no timing. Differences: rms over the 100x40 cells / range of the field.
The tutorial's scheme for species and enthalpy, `div(phi,Yi_h) Gauss limitedLinear 1`, uses **one** limiter for all 53 species and h, the strictest of them.
`linear` = central, no limiter. "Own limiter" = `limitedLinear 1` for each field separately.

| gap between shared limiter and `linear` | 100x40 | 200x80 | order |
|---|---|---|---|
| T | 8.6e-3 | 3.8e-3 | 1.2 |
| CO2 | 8.9e-3 | 3.8e-3 | 1.2 |
| OH | 7.7e-3 | 2.8e-3 | 1.5 |
| heat release [W/m] | 2188.3 against 2139.7 | 2162.3 against 2142.7 | 1.3 |

- **The gap falls with the mesh, at about first order.** So the two schemes go to the same flame, and the shared limiter is a first-order error of the tutorial's settings, not a different solution.
- `linear` itself moves much less from 100x40 to 200x80: T 7.3e-4, heat 0.14 % (OH 5.2e-3).
- Our solver (central, no limiter; tight chemistry) against `linear`: T 4.1e-4 and OH 9.8e-4 on 100x40; T 2.4e-4 and OH 6.0e-4 on 200x80.
- Own limiter against `linear` on 100x40, both at 0.76 s: T 4.2e-4, CO 1.7e-3, OH 1.4e-3, heat 0.07 %. In every gated field this is less than `linear`'s own change from 100x40 to 200x80 (CO 3.2e-3, OH 5.2e-3, heat 0.14 %)
  (`raw/settled-100x40.txt`, `raw/shared-limiter.txt`).

How the 200x80 run was made: the 100x40 run with the shared limiter at 0.5 s, mapped onto 200x80, then 0.12 s further at maxCo 0.4. In its last 0.03 s, T still moved by 3.5e-4 and heat by 0.02 %, a tenth of the gap or less.
Not shown: 400x160, and the shared limiter during ignition.

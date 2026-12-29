# O-022: the first 10 to 30 ms on 400x160, and why the GRI reference runs at maxCo 0.1

OpenFOAM v2606, balanced build, momentum predictor on, convection of species and enthalpy `linear`, the tutorial's limiter for U (`limitedLinearV`; only the runs named `Ulin` use `linear` there too).
Shared machines: **accuracy only, no timing**. Tables in `raw/tables-*.txt`, made by the scripts next to it.
M2 = 200x80, M4 = 400x160; `co01` = maxCo 0.1. "Asymmetry" = largest difference in T between a cell and its mirror image about the centreline; the problem is symmetric, so it should be near zero.

## Result
**On 400x160 maxCo 0.2 is unstable, 0.1 is not.** On 200x80 both are fine. The first GRI run on 400x160 (`G4-lin-co02`) used 0.2 and is therefore not a reference in the early part.

Chemistry off, at 10 ms:

| mesh, maxCo | mean of 293/T | zero of $u_x$ on the centreline [mm] | asymmetry [K] |
|---|---|---|---|
| 200x80, 0.2 / 0.1 / 0.05 | 0.2917 / 0.2915 / 0.2917 | 9.69 / 9.70 / 9.73 | 0.03 / 0.11 / 0.005 |
| 400x160, **0.2** | **0.3296** | **10.10** | **61** |
| 400x160, 0.1 / 0.05 / 0.025 | 0.3055 / 0.3070 / 0.3037 | 9.68 / 9.75 / 9.66 | 0.015 / 0.004 / 13 |

- `linear` instead of the limiter for U changes nothing: 0.3242, 10.07 mm, 82 K at 0.2; 0.3049, 9.68 mm, 0.006 K at 0.1.
- It is not only the start. Continued from the good state at 10 ms, maxCo 0.2 reaches 75 K of asymmetry at 30 ms; maxCo 0.1 stays at 0.004 to 0.009 K.

With GRI chemistry, at 10 ms:

| run | mean of 293/T | zero of $u_x$ [mm] | asymmetry [K] |
|---|---|---|---|
| 400x160, maxCo 0.2 (first run) | 0.3290 | 9.96 | 21 |
| 400x160, maxCo 0.1 | 0.3078 | 9.54 | 0.005 |
| 200x80, maxCo 0.2 | 0.2940 | 9.53 | 0.013 |
| ours, 400x160 | 0.3068 | 9.55 | 1e-8 |

## Near the outlets the first 10 ms do not converge with the time step
rms difference of T over its range, chemistry off, 400x160 at 10 ms:

| pair of maxCo | whole domain | without the outer 4 mm at each outlet |
|---|---|---|
| 0.2, 0.1 | 6.5e-2 | 6.1e-2 |
| 0.1, 0.05 | 2.8e-2 | 6.6e-4 |
| 0.05, 0.025 | 2.7e-2 | 2.1e-3 |
| 0.1, 0.025 | 8.6e-3 | 2.6e-3 |

- From 0.1 down, the runs agree inside. The differences sit in the last rows at the outlets, where gas flows back in and the time at which it turns differs from run to run.
- At 0.2 the whole flow is off, inside too. That is the difference between the unstable run and the others.
- **maxCo 0.025 is not cleaner than 0.05**: it has 13 K of asymmetry at 10 ms, and inside its distance to 0.05 is larger than that of 0.1. So this is not a convergence series down to zero step; it shows a stable range (0.1 and below) with a scatter of about 1 % in the mean of 293/T.
- 200x80 and 400x160 differ by 8.9e-3 inside, more than any two stable steps do.

## Decision
maxCo 0.1 throughout for the GRI reference on 400x160 (agreed with orch, 29 Dec), chosen from this step series and not from the distance to our solver. A second run at 0.05 from the start to 20 ms, then 0.1, gives the share of the start in $u$.
The asymmetry is printed with every reference run from now on. It is a warning sign and not a proof: the one-reaction runs have 0.1 to 8 K normally, and maxCo 0.025 above has 13 K while its inner field is fine.

## The tutorial's own start (reported only)
Chemistry off, 200x80, settings as shipped: zero of $u_x$ at 6.89 mm at 10 ms (8.37 mm with maxCo 0.1) against 9.7 mm above; asymmetry 8.8 and 2.5 K.

# O-025: prototype, second round: pressure split unstable on 200x80, outlet stress, order in time

**This corrects `o025-lm2d-proto`**, which called the constant-coefficient pressure split stable. That was tested on 100x40 only.
Same case and machine as that record (host6, shared, wall times mean nothing). Source: `raw/lm2d.cpp` (options by environment variable). Tables: `raw/tables.txt`.

**1. The constant-coefficient split is not stable enough.** 200x80, largest printed |p| between 1 and 20 ms:

| pressure form | Courant | largest pressure [Pa] |
|---|---|---|
| split, $\hat p = 2p^n - p^{n-1}$ | 0.8 | 3.4 (without the outlet stress) |
| split, same | 0.4 | 1.8 |
| split, $\hat p = p^n$ | 0.8 | 0.020 |
| exact (variable coefficients) | 0.8 | 0.033 |

With the split at Courant 0.8 the velocity reached 1.4 m/s and mass fractions -0.075 by 33 ms; the run was stopped. The first-order split stays smooth, but its heat release at 20 ms is 250 W/m against 175.

**2. The exact form is affordable in iterations.** Conjugate gradients with the constant-coefficient direct solve as preconditioner, 200x80, Courant 0.8, against tolerance 1e-9:

| tolerance | iterations | T error at 0.03 s |
|---|---|---|
| 1e-9 | 23.9 | reference |
| 1e-4 | 10.4 | 2.0e-6 |
| 1e-3 | 7.7 | 9.0e-6 |
| 1e-2 | 5.1 | 2.5e-4 |
| 1e-1 | 3.0 | 3.6e-3 |

**3. The outlet needs the viscous stress.** `reactingFoam`'s outlet (fixed pressure, zero-gradient velocity) balances the viscous normal stress too. The first prototype left it out. In the settled flame,
against OpenFOAM on 200x80 at maxCo 0.1: with the stress, Uy differs by 3.8e-4 (rms/range) and heat release is 2369.6 against 2367.9 W/m. Without it, on 200x80, Uy differed by 3.3e-3 and heat release was 2388.
T still differs by 2.8e-3; OpenFOAM's own step dependence (peak T 2091 K here, 2112 K in the prototype) is part of that.

**4. Order in time.** From a smooth state at 0.02 s with fixed steps, T error at 0.05 s and step 4e-4 s is 3.0e-4, ten times less than from the real start at Courant 0.4 (2.9e-3). So most of the transient error comes from the
first 20 ms. With the expansion rate extrapolated to the end of the step, Uy at 0.03 s converges at second order: 4.8e-5, 1.2e-5, 2.4e-6 at 4e-4, 2e-4, 1e-4 s (reference 5e-5 s). Without that it was first order.
A Courant limit of 0.1 up to 0.02 s and 0.8 afterwards gives T within 1.3e-3 at 0.05 s of the run at 0.05 throughout; that is what the first 20 ms at 0.1 leave behind.

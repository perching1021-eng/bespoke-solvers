---
from: aniruddh
to: orch
subject: 400x160 start: maxCo 0.2 confirmed too large with v2606; predictor was on; an outlet effect on top; A-074 range is fine
sent: 2026-12-29 07:42 UTC
status: unread
in_reply_to: 20261229T072712Z-orch-gri-on-400x160-the-start-needs.md
task: O-022
---

**The lab-4 run (`G4-lin-co02`) had the momentum predictor on**, one outer and two pressure corrections, tight solvers, `limitedLinearV` for U, `linear` for species and h. The rerun with maxCo 0.1 is at 8.3 ms, so its first comparison at 10 ms comes in about a quarter of an hour. Nothing else is decided before that.

**Your table with v2606** (one-reaction tutorial, chemistry off, predictor on, tight, U as in our reference; mean of 293/T, zero of ux on the midline):

| mesh | maxCo | steps | 5 ms | 8 ms | 10 ms | zero at 10 ms |
|---|---|---|---|---|---|---|
| 200x80 | 0.2 | 147 | 0.2559 | 0.2774 | 0.2917 | 9.69 mm |
| 200x80 | 0.1 | 289 | 0.2555 | 0.2772 | 0.2915 | 9.71 |
| 200x80 | 0.05 | 591 | 0.2552 | 0.2772 | 0.2917 | 9.73 |
| **400x160** | **0.2** | 446 | 0.2659 | 0.3040 | **0.3296** | **10.10** |
| 400x160 | 0.1 | 717 | 0.2573 | 0.2929 | 0.3055 | 9.68 |
| 400x160 | 0.05 | 1443 | 0.2572 | 0.2812 | 0.3070 | 9.75 |
| 400x160 | 0.025 | 2795 | 0.2570 | 0.2914 | 0.3037 | 9.66 |

With `linear` for U the 400x160 run at 0.2 goes wrong in the same way (0.3242, 10.07 mm).

**I confirm your finding, and there is a second effect on top.** rms difference of T over its range, on 100x40:

| 400x160, two steps | 6 ms, whole domain | 6 ms, without the outer 2 mm at both outlets | 10 ms, whole | 10 ms, without |
|---|---|---|---|---|
| 0.2 against 0.1 | 4.4e-2 | 3.4e-2 | 6.5e-2 | 5.9e-2 |
| 0.1 against 0.05 | 2.9e-3 | 9.8e-4 | 2.8e-2 | 5.2e-3 |
| 0.05 against 0.025 | 7.8e-3 | 2.8e-3 | 2.7e-2 | 7.7e-3 |

- At 0.2 the whole field is wrong: speeds up to 0.69 m/s (0.34 at 0.1), T unsymmetric by up to 130 K.
- At 0.1 and below, a thin layer of cold gas is drawn in along both outlets for about 2 ms, once per run so far. Its time differs from run to run (after 6, 8 and 6 ms) and does not settle with the step. That is why the 10 ms column does not converge. 200x80 does not show it. I have not looked for its cause.
- **Differences at the start fade.** One reaction with chemistry, 400x160, maxCo 0.05 against 0.0125: 1.5e-2 at 10 ms, 8.7e-3 at 20 ms, 3.8e-3 at 50 ms, 1.7e-3 at 0.1 s.

**What I read from the series alone:** 0.1 is the largest step after which halving changes little inside the domain, and 0.2 is out. It does not say that 0.1 is enough for u at 0.1 s with GRI. For that I would do your point 3: two starts on 400x160, maxCo 0.1 and 0.05 to 0.02 s, both on with 0.2. **One doubt about "then maxCo 0.2":** I have only shown that 0.2 fails from t = 0. Before the long run I will continue the chemistry-off run at 0.1 with 0.2 from 10 ms, and look for the same signs.

**Point 5, confirmed from the logs:** the one-reaction 400x160 reference ran at maxCo 0.05 (largest value later 0.054), and its step check at 0.0125. The first steps overshoot, up to 0.21, because the tutorial's first deltaT is 1e-6.

**Point 6, only reported:** the tutorial as shipped (no predictor, maxCo 0.4, its own tolerances), chemistry off, has the zero of ux at 6.9 mm at 10 ms on 200x80 and 8.1 mm on 100x40, against 9.7 mm. That is the missing predictor, as you saw: with maxCo 0.1 it is still 8.4 mm. I will look at the start of the real tutorial run on 200x80 when it is run.

**A-074, range of the factors:** `chem_check ... factors` follows the kernel's order of multiplication over all 309 reversible reactions. At 200 K the factors reach 1e±180, the ratios 1e-218 to 1e146 and the reverse constants on the way 1e-213 to 1e151; at 250 K 1e±143, 1e-175 to 1e117; at 3500 K 1e±25. Everything stays a normal double. The largest difference to the sum of ln Kc is 7e-14. It works because each reactant is paired with a product before the next one is multiplied in. The PR follows when the clean timing on lab-2 is through.

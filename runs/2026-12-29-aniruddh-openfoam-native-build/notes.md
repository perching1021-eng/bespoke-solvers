# OpenFOAM built with -O3 -march=native: does it compute the same? (O-027, light tuning)

ADR-0010 lists a native build as one of the light tunings of OpenFOAM. host6, OpenFOAM v2606, own platform `linux64GccDPInt32OptNative` next to the shipped one (`-march=native -O3` as c++OPT). `reactingFoam` and `blockMesh` are built with all their libraries; `ldd` shows none from the shipped platform.
`decomposePar` did not link (metis, scotch and kahip are not built there); the shipped one is used for it. That is outside the timed part.

Test: plain GRI, 100x40, first 4 ms (38 steps), one core. Difference of T over all cells:

| compared | tutorial settings | tight linear solvers |
|---|---|---|
| native against shipped | rms 0.32 K, largest 1.0 K | rms 0.066 K, largest 0.48 K |
| shipped against shipped, one inlet at 0.100001 instead of 0.1 m/s | rms 0.31 K, largest 3.8 K | rms 0.061 K, largest 0.50 K |
| shipped twice, nothing changed | 0 | not run |

- **The native build is as close to the shipped one as the shipped one is to itself after a change of 1e-5 in one inlet.** So it computes the same problem; 0.3 K is 2e-4 of the range of T, the cap is 1e-2.
- The first steps agree to about 10 digits. The rest is OpenFOAM's own sensitivity. Tighter linear solvers make it five times smaller; what remains was not traced.
- With TDAC: rms 0.38 K, largest 5.6 K (near an outlet).
- In `nat3` the rows "+ 1e-10" are exactly zero because `foamDictionary` rounds to six digits: the change never reached the case. They show nothing and are replaced by `nat4`.
- No timing: other runs shared the machine.

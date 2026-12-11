# channel395 run `new`: u+(y+) against the DNS

Averages: channel395 statistics: time average over t = 1000.000 .. 4000.000, 1500 samples (15000 steps).

| quantity | channel395 | DNS |
|---|---|---|
| u_tau (from the driving force) | 0.00783 | 0.00790 (Re_tau 395 with nu 2e-5) |
| u_tau (from the wall gradient) | 0.00783 |  |
| Re_tau = u_tau h / nu | 391.4 | 392.2 (MKM) |
| U_bulk+ = Ubar / u_tau | 17.05 | 17.54 |
| U+ at the last cell, y/h = 0.949 | 19.45 | 20.11 (centreline 20.13) |
| C_f = 2 (u_tau / Ubar)^2 | 6.877e-03 | 6.497e-03 |

Error in u+ against the DNS at each code's cell centres (DNS interpolated in log y+), as max |error| / mean error (cells):

| region | y+ range | channel395 |
|---|---|---|
| viscous sublayer | 0–5 | 0.01 / +0.01 (1) |
| buffer layer | 5–30 | 0.27 / -0.14 (5) |
| log layer | 30–78 | 0.28 / -0.27 (6) |
| outer layer | 78–391 | 0.67 / -0.52 (13) |

Overall, channel395: max |Δu+| = 0.67 at y+ = 371.3; rms Δu+ = 0.42.

Checks (channel395): total shear stress −u'v' + (nu + nu_t) dU/dy vs u_tau² (1 − y/h): max deviation 0.050 u_tau² (statistical convergence; 0 when fully converged). Lower/upper half asymmetry of U: 0.012 of max U. Mean nu_t / nu: max 0.46 at y+ = 149.

The rms values are the resolved part only (LES), in both codes: the DNS includes all scales.

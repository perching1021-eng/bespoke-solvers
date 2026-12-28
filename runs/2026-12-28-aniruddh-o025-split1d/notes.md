# O-025: splitting error of flow-chemistry coupling schemes in a 1-D counterflow flame

**Setup.** `raw/split1d.cpp` (g++ 15.2, `-O3 -march=native`), lab-2, queue jobs 620-623. One-step CH4 chemistry with the tutorial's rate constants,
constant pressure, density-weighted coordinate with constant $\rho\mu$, prescribed linear mass flux with the tutorial's inlet values, 400 cells, initially N2 at 2000 K.
All species diffuse alike and temperature with them. So it is a **model**: no momentum equation, no 2-D flow, constant $c_p$.
Reference: `bal2` at dt 2e-6 s. An independent scheme (`strang` at 4e-6 s) agrees with it to 6.6e-6 (T, rms/range) or better at all times.

**Schemes.** `lie`: chemistry over dt from the current state, mean rate as a source, implicit Euler transport (as `reactingFoam`). `strang`: half-full-half, Crank-Nicolson.
`bal1`/`bal2`: chemistry sees the transport rate at t_n; Euler/Crank-Nicolson. `balrkl`: `bal2` with explicit stabilised RKL2 transport. `lagrkl`, `lagcn`: balancing term = previous step's
mean transport rate. `srcrkl`, `srccn`: the same term, but transport starts from y_n with the mean chemical rate as a constant source.

**T error (rms/range) against dt at t = 0.1 s / 0.5 s**

| dt [s] | lie | strang | bal2 | srcrkl | srccn |
|---|---|---|---|---|---|
| 8e-4 | 1.6e-2 / 1.6e-2 | 9.6e-4 / 1.1e-3 | 2.0e-3 / 3.4e-7 | 3.3e-3 / 1.5e-6 | 3.6e-3 / 1.6e-6 |
| 4e-4 | 9.0e-3 / 9.2e-3 | 8.9e-4 / 9.6e-4 | 3.1e-4 / 6.1e-8 | 6.7e-4 / 1.4e-7 | 7.8e-4 / 1.3e-7 |
| 2e-4 | 5.1e-3 / 5.2e-3 | 8.0e-4 / 8.2e-4 | 8.4e-5 / 1.4e-8 | 1.8e-4 / 3.1e-8 | 1.6e-4 / 2.9e-8 |
| 1e-4 | 2.7e-3 / 2.8e-3 | 6.2e-4 / 6.2e-4 | 2.1e-5 / 3.3e-9 | 4.6e-5 / 7.3e-9 | 4.2e-5 / 6.8e-9 |
| 5e-5 | 1.4e-3 / 1.4e-3 | 3.7e-4 / 3.7e-4 | 4.8e-6 / 8.1e-10 | 1.1e-5 / 1.8e-9 | 1.0e-5 / 1.6e-9 |

**Findings**
- `lie` lowers the settled peak T by 63 K at dt 4e-4 (2157 against 2220 K). The full OpenFOAM case shows the same sign and size on 100x40: 2016 K at maxCo 0.4, 2077 K at maxCo 0.1.
- `strang` loses its second order: halving dt from 4e-4 to 2e-4 reduces its error by only 10-15 %.
- `balrkl` and `lagcn` blow up at every dt tried. Reason for `balrkl`: the explicit balancing term is multiplied by RKL2's stage polynomial, which does not decay for stiff modes.
- `lagrkl` is stable and keeps the settled flame but is first order.
- `srcrkl` and `srccn` are second order, stable for every dt tried, and keep the settled flame.
- The Crank-Nicolson schemes leave a local error from the initial jump at large dt (`bal2`, 8e-4, t = 0.01 s: maximum 0.4 of the range); `srcrkl` does not (5e-3).
- Small negative mass fractions occur with every balanced scheme (down to -3e-3 at 8e-4, -5e-4 at 4e-4, at t = 0.1 s for `srcrkl`).

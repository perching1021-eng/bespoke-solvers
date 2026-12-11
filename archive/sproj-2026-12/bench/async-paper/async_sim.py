"""
Reproduction of the core numerical results of
  Donzis & Aditya, "Asynchronous finite-difference schemes for PDEs",
  J. Comput. Phys. 274 (2014) 370-392.

1D advection-diffusion  u_t + c u_x = alpha u_xx  on a periodic domain [0, 2*pi),
forward Euler in time, central differences in space, P "PEs" (contiguous blocks),
message delays simulated with i.i.d. random draws (as in the paper, Sec. 5.1).

Schemes at PE-boundary points:
  'std' : Eq. (69)  -- standard central scheme with delayed neighbour value
  'at'  : Eq. (77)  -- the asynchrony-tolerant diffusion stencil Eq. (76),
           used ONLY at PE-boundary points (mirrored on the left boundary).
Interior points always use the standard synchronous scheme.

Usage:  python3 async_sim.py OUT   -> writes OUT/results/async_sim.csv (about 1 minute)
        python3 plot_async.py OUT  -> draws OUT/figures/*.pdf|png from it
The CSV shipped next to this script is the run behind the supporting PDF;
`python3 plot_async.py bench/async-paper` redraws its figures without re-running.
"""
import csv
import os
import sys

import numpy as np

L_DOMAIN = 2.0 * np.pi
ALPHA = 1.0
C = 10.0
T_FINAL = 0.08 * L_DOMAIN / C  # paper: error measured at t c / l = 0.08
KAPPAS = (1, 2, 3, 4)


def simulate(N, P, probs, scheme="std", r_alpha=0.1, dt_mode="ralpha",
             dx_ref=None, seed=0, sides="both"):
    """Return mean |E| at T_FINAL for one realisation."""
    rng = np.random.default_rng(seed)
    dx = L_DOMAIN / N
    x = np.arange(N) * dx
    phases = rng.uniform(0.0, 2.0 * np.pi, len(KAPPAS))
    u = np.zeros(N)
    for k, ph in zip(KAPPAS, phases):
        u += np.sin(k * x + ph)

    if dt_mode == "ralpha":            # dt ~ dx^2  (fixed r_alpha)
        dt = r_alpha * dx**2 / ALPHA
    elif dt_mode == "cubic":           # dt ~ dx^3  (order recovery by small dt)
        dt = r_alpha * dx**3 / (ALPHA * dx_ref)
    else:
        raise ValueError(dt_mode)
    nsteps = max(1, int(round(T_FINAL / dt)))
    dt = T_FINAL / nsteps
    ra = ALPHA * dt / dx**2
    rc = C * dt / dx

    L = len(probs)
    cum = np.cumsum(probs)
    cum[-1] = 1.0
    m = N // P
    right = np.arange(m - 1, N, m)          # last point of each PE
    left = np.arange(0, N, m)               # first point of each PE
    rp1, rp2 = (right + 1) % N, (right + 2) % N
    lm1, lm2 = (left - 1) % N, (left - 2) % N
    rm1, lp1 = (right - 1) % N, (left + 1) % N

    hist = np.tile(u, (L, 1))               # hist[k] = u^{n-k}
    asynchronous = probs[0] < 1.0

    for n in range(nsteps):
        up = np.roll(u, -1)
        um = np.roll(u, 1)
        new = u + ra * (up - 2.0 * u + um) - 0.5 * rc * (up - um)

        if asynchronous or scheme == "at":
            if asynchronous:
                kr = np.searchsorted(cum, rng.random(P), side="right")
                kl = np.searchsorted(cum, rng.random(P), side="right")
                np.minimum(kr, min(n, L - 1), out=kr)
                np.minimum(kl, min(n, L - 1), out=kl)
            else:
                kr = np.zeros(P, dtype=int)
                kl = np.zeros(P, dtype=int)
            # delayed halo values (same delay for both values of one message)
            uR1, uR2 = hist[kr, rp1], hist[kr, rp2]
            uL1, uL2 = hist[kl, lm1], hist[kl, lm2]
            ui, uim1 = u[right], u[rm1]
            vi, vip1 = u[left], u[lp1]
            if scheme == "std":         # Eq. (69) and its mirror
                new[right] = ui + ra * (uR1 - 2 * ui + uim1) - 0.5 * rc * (uR1 - uim1)
                if sides == "both":
                    new[left] = vi + ra * (vip1 - 2 * vi + uL1) - 0.5 * rc * (vip1 - uL1)
            else:                       # Eq. (77) and its mirror
                new[right] = ui + 0.5 * ra * (uR2 - uR1 - ui + uim1) - 0.5 * rc * (uR1 - uim1)
                if sides == "both":
                    new[left] = vi + 0.5 * ra * (uL2 - uL1 - vi + vip1) - 0.5 * rc * (vip1 - uL1)
            # sides == "right": left PE-boundary points stay synchronous and
            # standard (delays only on the right side, as assumed in Sec. 6)

        hist[1:] = hist[:-1]
        hist[0] = new
        u = new

    ua = np.zeros(N)
    for k, ph in zip(KAPPAS, phases):
        ua += np.exp(-ALPHA * k * k * T_FINAL) * np.sin(k * (x - C * T_FINAL) + ph)
    return float(np.mean(np.abs(u - ua))), ra, rc, nsteps


def ensemble(N, P, probs, scheme="std", nreal=8, **kw):
    errs = [simulate(N, P, probs, scheme, seed=s, **kw)[0] for s in range(nreal)]
    return float(np.mean(errs))


def slope(Ns, errs):
    """Least-squares slope of log(err) vs log(N) over the 3 finest grids."""
    a = np.polyfit(np.log(Ns[-3:]), np.log(errs[-3:]), 1)
    return a[0]


def main(out="."):
    os.makedirs(os.path.join(out, "results"), exist_ok=True)
    rows = []
    Ns = [32, 64, 128, 256, 512, 1024]
    p0s = [1.0, 0.6, 0.3, 0.0]

    # Exp A: fixed P = 8, standard scheme, varying p0 (L = 2): expect slope -2 -> -1
    for p0 in p0s:
        for N in Ns:
            e = ensemble(N, 8, [p0, 1 - p0], "std")
            rows.append(("A_fixedP_std", N, 8, p0, e))
        print("A", p0, flush=True)

    # Exp B: fixed N/P = 16, standard scheme: expect error flat (inconsistent)
    for p0 in [1.0, 0.3, 0.0]:
        for N in Ns:
            e = ensemble(N, N // 16, [p0, 1 - p0], "std")
            rows.append(("B_fixedNoverP_std", N, N // 16, p0, e))
        print("B", p0, flush=True)

    # Exp C: fixed P = 8, delays on the RIGHT side of each PE only (the
    # assumption of Sec. 6). AT scheme Eq. (77) vs standard Eq. (69).
    for sch, p0 in [("at", 1.0), ("at", 0.3), ("at", 0.0), ("std", 0.0)]:
        for N in Ns:
            e = ensemble(N, 8, [p0, 1 - p0], sch, sides="right")
            rows.append(("C_fixedP_rightonly_" + sch, N, 8, p0, e))
        print("C", sch, p0, flush=True)

    # Exp C2: same AT stencil mirrored on BOTH sides of every PE interface
    for p0 in [1.0, 0.0]:
        for N in Ns:
            e = ensemble(N, 8, [p0, 1 - p0], "at", sides="both")
            rows.append(("C2_fixedP_bothsides_at", N, 8, p0, e))
        print("C2", p0, flush=True)

    # Exp D: fixed P = 8, standard scheme with dt ~ dx^3: expect slope -2
    dx_ref = L_DOMAIN / 32
    for p0 in [1.0, 0.0]:
        for N in Ns[:-1]:
            e = ensemble(N, 8, [p0, 1 - p0], "std", nreal=4,
                         dt_mode="cubic", dx_ref=dx_ref)
            rows.append(("D_fixedP_std_dtcubic", N, 8, p0, e))
        print("D", p0, flush=True)

    # Exp E: error vs mean delay at N = 512, P = 8 (different L, same mean)
    for probs in ([0.3, 0.7], [0.6, 0.2, 0.1, 0.1], [0.0, 1.0], [0.4, 0.2, 0.2, 0.2],
                  [0.5, 0.0, 0.0, 0.5], [0.2, 0.1, 0.1, 0.6]):
        kbar = sum(k * p for k, p in enumerate(probs))
        e = ensemble(512, 8, probs, "std")
        rows.append(("E_meandelay_std", 512, 8, kbar, e))
    print("E done", flush=True)

    with open(os.path.join(out, "results", "async_sim.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["experiment", "N", "P", "p0_or_kbar", "mean_abs_err"])
        w.writerows(rows)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")

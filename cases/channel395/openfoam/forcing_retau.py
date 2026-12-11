#!/usr/bin/env python3
"""Re_tau from the meanVelocityForce gradient in a pimpleFoam log, per time window (O-007).

    python3 forcing_retau.py CASE/log.pimpleFoam [--window 200] [--from T0] [--to T1] [--nu 2e-5] [--delta 1]

With the bulk velocity held fixed, the mean forcing gradient G balances the wall shear over a window, so u_tau = sqrt(G delta) and
Re_tau = u_tau delta / nu (same definition as to_profile.py and our solver). Prints one line per window and the mean over [--from, --to].
The per-window values scatter (turbulence); their spread over windows of a statistically steady stretch is a rough error bar.
Stdlib only.
"""
import argparse
import math
import re
import sys


def series(path):
    """[(t, G)] with the last 'pressure gradient = G' of each time step."""
    out = []
    for s in re.split(r"^Time = ", open(path).read(), flags=re.M)[1:]:
        t = float(s.split("\n", 1)[0].split()[0])
        g = re.findall(r"pressure gradient = ([-0-9.eE+]+)", s)
        if g:
            out.append((t, float(g[-1])))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("log")
    ap.add_argument("--window", type=float, default=200.0)
    ap.add_argument("--from", dest="t0", type=float, default=None, help="start of the averaging range (default: first step)")
    ap.add_argument("--to", dest="t1", type=float, default=None, help="end of the averaging range (default: last step)")
    ap.add_argument("--nu", type=float, default=2e-5)
    ap.add_argument("--delta", type=float, default=1.0)
    a = ap.parse_args()
    G = series(a.log)
    if not G:
        sys.exit(f"{a.log}: no 'pressure gradient' lines")
    re_tau = lambda g: math.sqrt(max(g, 0.0) * a.delta) * a.delta / a.nu
    t0 = a.t0 if a.t0 is not None else G[0][0] - 1e-9
    t1 = a.t1 if a.t1 is not None else G[-1][0]
    t = a.t0 if a.t0 is not None else 0.0          # windows of the listing start at --from and stop at --to
    while t < t1 - 1e-9:
        hi = min(t + a.window, t1)
        v = [g for tt, g in G if t < tt <= hi + 1e-9]
        if v:
            print(f"t {t:7.1f}-{hi:7.1f} ({len(v):6d} steps): Re_tau {re_tau(sum(v) / len(v)):6.1f}")
        t += a.window
    v = [g for tt, g in G if t0 < tt <= t1 + 1e-9]
    w = [re_tau(sum(x) / len(x)) for x in
         ([g for tt, g in G if t0 + k * a.window < tt <= t0 + (k + 1) * a.window] for k in range(int((t1 - t0) // a.window)))
         if x]
    sd = (sum((x - sum(w) / len(w)) ** 2 for x in w) / (len(w) - 1)) ** 0.5 if len(w) > 1 else float("nan")
    print(f"mean over ({t0:g}, {t1:g}]: {len(v)} steps, Re_tau {re_tau(sum(v) / len(v)):.1f}"
          f"  (spread of {len(w)} window means: sd {sd:.1f}, sd/sqrt(n) {sd / max(len(w), 1) ** 0.5:.1f})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Iterations per step, averaged over 60 evenly spaced steps of a run: python3 average.py CASE. Beside them the solver's own counts for the same steps."""
import glob
import re
import sys
import numpy as np
from proto import HERE, Level, Multigrid, cg, count, lines, problem
KINDS = {"lines (today)": None, "V jacobi 1+1": dict(), "V jacobi 1+1, bottom pairs": dict(bottom="pairs"), "V jacobi 2+2": dict(nu=2)}
for case in sys.argv[1:]:
    names = sorted({f.rsplit("/", 1)[1].rsplit(".", 1)[0] for f in glob.glob(f"{HERE}prob/{case}/*.0")}, key=float)
    out = {k: [] for k in KINDS}
    for name in names:
        kx, ky, dx, dy, b, dt = problem(case, name)
        l, size, n = Level(kx, ky, dx, dy), np.sqrt((b * b).sum()), np.sqrt(b.size)
        for k, o in KINDS.items():
            h = cg(l.A, lines(*b.shape, dx, dy) if o is None else Multigrid(kx, ky, dx, dy, **o), b, 1e-3 * size)
            out[k].append((count(h, 1e-3 * size), count(h, max(1e-3 * size, 1e-3 / dt * n))))
    print(f"{case}: {len(names)} steps, t = {names[0]} to {names[-1]}\n   iterations per step: relative stop | with the absolute stop | most, relative")
    for k, v in out.items():
        v = np.array(v)
        print(f"   {k:28s} {v[:, 0].mean():.2f} | {v[:, 1].mean():.2f} | {v[:, 0].max()}")

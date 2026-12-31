#!/usr/bin/env python3
"""CG with two all-reduces per iteration: (d.Ad, r.Ad, Ad.Ad) together, the new residual norm from them; then r.z. Same iteration counts as the usual form?"""
import glob
import numpy as np
from proto import HERE, Level, Multigrid, cg, count, lines, problem
same = n = 0
worst = 0.0
for case in ("one-200", "gri-200-60", "one-400", "one-800"):
    for name in sorted({f.rsplit("/", 1)[1].rsplit(".", 1)[0] for f in glob.glob(f"{HERE}prob/{case}/*.0")}, key=float):
        kx, ky, dx, dy, b, dt = problem(case, name)
        l = Level(kx, ky, dx, dy)
        for M in (lines(*b.shape, dx, dy), Multigrid(kx, ky, dx, dy)):
            size = np.sqrt((b * b).sum())
            h = cg(l.A, M, b, 1e-3 * size)
            r, d, rz0, rr, g = b.copy(), 0, 1, size**2, [size]
            while g[-1] > 1e-3 * size and len(g) < 100:
                z = M(r)
                rz = (r * z).sum()
                d = z + (rz / rz0 if len(g) > 1 else 0) * d
                rz0, q = rz, l.A(d)
                a = rz / (d * q).sum()
                rr = rr - 2 * a * (r * q).sum() + a * a * (q * q).sum()
                r = r - a * q
                g.append(np.sqrt(max(rr, 0)))
                worst = max(worst, abs(g[-1] / np.sqrt((r * r).sum()) - 1))
            n += 1
            same += len(g) == len(h)
print(f"same number of iterations in {same} of {n} solves; largest relative error of the residual norm {worst:.1e}")

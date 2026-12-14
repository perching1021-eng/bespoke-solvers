"""A-063 (orch 13:59 UTC): old (main before batch C) and new (C1a, pimpleFoam's per-cell) peak Courant numbers on channel395 restart
fields. Usage: python3 -I cflsample.py GRID DIR [DIR ...]   (each DIR holds restart.bin + restart.txt).
restart.bin = u, v, w, p as global nx*ny*nz float64, x fastest (u at x-face i, v at y-face j = the bottom face of cell j with j = 0 the
wall, w at z-face k). old = dt * max_cells(|u_i|/dx + |v_j|/dy_j + |w_k|/dz) (main's Channel::cfl, low faces only);
new = dt * max_cells(sum_dir (|lo| + |hi|) / (2 d_dir)) (C1a). dt = restart.txt line 1, field 3 (the dt the step was taken with)."""
import statistics
import sys
from pathlib import Path
import numpy as np


def grid(path):
    g = Path(path).read_text().split("\n"); nodes = {}; i = 0
    while i < len(g):
        t = g[i].split()
        if len(t) == 2 and t[0] in "xyz" and t[1].isdigit():
            n = int(t[1]); nodes[t[0]] = np.array([float(v) for v in g[i + 1:i + 2 + n]]); i += n + 2
        else:
            i += 1
    return nodes


nodes = grid(sys.argv[1])
nx, ny, nz = (len(nodes[a]) - 1 for a in "xyz")
dx = nodes["x"][1] - nodes["x"][0]; dz = nodes["z"][1] - nodes["z"][0]; dy = np.diff(nodes["y"])[None, :, None]
rows = []
print(f"{'field':<34} {'t':>10} {'step':>6} {'dt':>9} {'old':>8} {'new':>8} {'new/old':>8} {'old j*':>6} {'new j*':>6}")
for d in map(Path, sys.argv[2:]):
    t, step, dt = (lambda f: (float(f[0]), int(f[1]), float(f[2])))((d / "restart.txt").read_text().split("\n")[0].split())
    a = np.fromfile(d / "restart.bin", dtype="<f8").reshape(4, nz, ny, nx)
    u, v, w = np.abs(a[0]), np.abs(a[1]), np.abs(a[2])
    oc = u / dx + v / dy + w / dz
    vp = np.concatenate([v[:, 1:, :], np.zeros_like(v[:, :1, :])], axis=1)
    nc = (u + np.roll(u, -1, axis=2)) / (2 * dx) + (v + vp) / (2 * dy) + (w + np.roll(w, -1, axis=0)) / (2 * dz)
    old, new = dt * oc.max(), dt * nc.max()
    jo, jn = np.unravel_index(oc.argmax(), oc.shape)[1], np.unravel_index(nc.argmax(), nc.shape)[1]
    rows.append(new / old)
    print(f"{d.parent.name + '/' + d.name:<34} {t:10.3f} {step:6d} {dt:9.6f} {old:8.5f} {new:8.5f} {new / old:8.4f} {jo:6d} {jn:6d}")
if len(rows) > 1:
    print(f"new/old over {len(rows)} fields: mean {statistics.mean(rows):.4f}  sd {statistics.stdev(rows):.4f}  "
          f"min {min(rows):.4f}  max {max(rows):.4f}  (j* = the peak cell's row; ny {ny}: rows 0-{ny // 2 - 1} bottom half)")

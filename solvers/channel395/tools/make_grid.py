#!/usr/bin/env python3
"""Write the channel395 grid file: node coordinates along x, y, z.

Reproduces blockMesh for the periodicPlaneChannel / channel395 blockMeshDict
(read 2026-12-11 from OpenFOAM v2606):
    hex (0 1 3 2 6 7 9 8)   (40 25 30) simpleGrading (1  10.7028 1)   # y: 0 -> 1
    hex (2 3 5 4 8 9 11 10) (40 25 30) simpleGrading (1 -10.7028 1)   # y: 1 -> 2
Grading formula from src/mesh/blockMesh/.../lineDivide.C:
    lambda = R**(1/(n-1)),  division_i = (1 - lambda**i) / (1 - lambda**n),
and a negative ratio means 1/|R| (gradingDescriptor.C).

Default: full double precision (needed: the FFT pressure solver requires x and
z spacings uniform to round-off). --digits 6 instead mimics what OpenFOAM
computes with: blockMesh writes points in ASCII with writePrecision 6 ('%.6g'),
which makes 2/30 spacings uneven at the 1e-7 level (assumption A13).

Other sizes (test grids, weak-scaling meshes): --nx --ny --nz (ny even: two
halves graded towards the walls with last/first ratio --ratio), --lx --ly --lz.

Usage: python3 make_grid.py [--digits 0|6] [--nx 40 --ny 50 --nz 30 --ratio 10.7028] [-o grid.dat]
"""
import argparse
import os


def graded(n, ratio):
    """Fractions 0..1 of n cells with last/first cell size = ratio (blockMesh)."""
    if ratio < 0:
        ratio = 1.0 / (-ratio)
    if ratio == 1.0:
        return [i / n for i in range(n + 1)]
    lam = ratio ** (1.0 / (n - 1))
    return [0.0] + [(1.0 - lam ** i) / (1.0 - lam ** n) for i in range(1, n + 1)]


def axis(start, end, n, ratio):
    return [start + f * (end - start) for f in graded(n, ratio)]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--digits", type=int, default=0)
    ap.add_argument("--nx", type=int, default=40)
    ap.add_argument("--ny", type=int, default=50)
    ap.add_argument("--nz", type=int, default=30)
    ap.add_argument("--ratio", type=float, default=10.7028)
    ap.add_argument("--lx", type=float, default=4.0)
    ap.add_argument("--ly", type=float, default=2.0)
    ap.add_argument("--lz", type=float, default=2.0)
    ap.add_argument("-o", "--out", default="grid.dat")
    a = ap.parse_args()
    if a.ny % 2:
        ap.error("--ny must be even (two graded halves)")

    h = a.ly / 2
    x = axis(0.0, a.lx, a.nx, 1.0)
    y = axis(0.0, h, a.ny // 2, a.ratio) + axis(h, a.ly, a.ny // 2, -a.ratio)[1:]  # merge the shared mid node
    z = axis(0.0, a.lz, a.nz, 1.0)

    fmt = (lambda v: f"{v:.{a.digits}g}") if a.digits > 0 else repr
    tmp = f"{a.out}.tmp.{os.getpid()}"   # A-066 (F1): written whole, then renamed, so a concurrent reader (ctest -j) never sees part
    with open(tmp, "w") as f:
        f.write("# channel395 grid: node coordinates; written by tools/make_grid.py\n")
        f.write(f"# blockMesh simpleGrading, rounded to {a.digits or 'full'} significant digits\n")
        for name, nodes in (("x", x), ("y", y), ("z", z)):
            f.write(f"{name} {len(nodes) - 1}\n")
            f.write("\n".join(fmt(v) for v in nodes) + "\n")
    os.replace(tmp, a.out)
    m = a.ny // 2
    print(f"wrote {a.out}: {len(x)-1} x {len(y)-1} x {len(z)-1} cells, "
          f"first/last wall cell dy = {y[1]-y[0]:.6g} / {y[-1]-y[-2]:.6g}, centre dy = {y[m+1]-y[m]:.6g}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Is the initial velocity in 0/ consistent with the mesh in constant/polyMesh? (T-002)

The tutorial's 0.orig/ fields are listed in blockMesh cell order. The stock Allrun runs
`renumberMesh -overwrite -constant`, which reorders the mesh but not 0/, so pimpleFoam starts from a
cell-permuted field. This script shows which order 0/U is in: it averages u over each y row, once
using the mesh's cell centres (what the solver sees) and once assuming blockMesh order (2 blocks of
40 x 25 x 30, x fastest). The order that gives a wall-bounded profile (small at the walls, large at
the centre) is the order of the data.

    postProcess -func writeCellCentres -time 0      # in the case, with OpenFOAM sourced: writes 0/Cy
    python3 check_initial_order.py <case>           # stdlib only

Exit code 0 if 0/U matches the mesh, 1 if it does not.
"""
import gzip
import re
import sys
from pathlib import Path


def internal_field(path: Path):
    if not path.exists() and Path(str(path) + ".gz").exists():
        path = Path(str(path) + ".gz")
    text = (gzip.open if path.suffix == ".gz" else open)(path, "rt").read()
    m = re.search(r"internalField\s+nonuniform\s+List<(vector|scalar)>\s*(\d+)\s*\(", text)
    if not m:
        sys.exit(f"{path}: no non-uniform internalField")
    kind, n = m.group(1), int(m.group(2))
    body = text[m.end():]
    if kind == "vector":
        vals = re.findall(r"\(\s*(\S+)\s+\S+\s+\S+\s*\)", body)[:n]
    else:
        vals = body[: body.find(")")].split()[:n]
    return [float(v) for v in vals]


def row_profile(y, u):
    """Mean u per row, rows = clusters of y values (gaps > 1e-4)."""
    order = sorted(range(len(y)), key=lambda i: y[i])
    rows, cur, last = [], [], None
    for i in order:
        if last is not None and y[i] - last > 1e-4:
            rows.append(cur)
            cur = []
        cur.append(i)
        last = y[i]
    rows.append(cur)
    return [sum(y[i] for i in r) / len(r) for r in rows], [sum(u[i] for i in r) / len(r) for r in rows]


def main():
    case = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    u = internal_field(case / "0" / "U")
    y = internal_field(case / "0" / "Cy")
    ys, mesh_prof = row_profile(y, u)
    nx, ny_half, nz = 40, 25, 30
    if len(u) != 2 * nx * ny_half * nz or len(ys) != 2 * ny_half:
        sys.exit(f"unexpected sizes: {len(u)} cells, {len(ys)} rows (expected the 40 x 50 x 30 channel395 mesh)")
    block_prof = []
    for b in range(2):
        for j in range(ny_half):
            s = sum(u[b * nx * ny_half * nz + (k * ny_half + j) * nx + i] for k in range(nz) for i in range(nx))
            block_prof.append(s / (nx * nz))
    print(f"{'y':>8} {'mesh order':>11} {'blockMesh order':>16}")
    for j in [0, 1, 2, 5, 12, 24, 25, 37, 47, 48, 49]:
        print(f"{ys[j]:8.4f} {mesh_prof[j]:11.5f} {block_prof[j]:16.5f}")
    # A wall-bounded profile: the wall rows are much slower than the centre rows.
    def wall_bounded(p):
        return max(p[0], p[-1]) < 0.3 * max(p[ny_half - 1], p[ny_half])
    ok_mesh, ok_block = wall_bounded(mesh_prof), wall_bounded(block_prof)
    if ok_mesh:
        print("OK: 0/U matches the mesh (wall-bounded profile in mesh order)")
        return 0
    print("MISMATCH: 0/U is not a wall-bounded profile on this mesh" +
          (" (it is one in blockMesh order: the mesh was renumbered without the fields)" if ok_block else ""))
    return 1


if __name__ == "__main__":
    sys.exit(main())

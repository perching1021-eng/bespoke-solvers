#!/usr/bin/env python3
"""Convert OpenFOAM's channel395 initial velocity (0.orig/U, cell-centred) to
the solver's raw field format, so both codes can start from the same flow.

OpenFOAM numbers the cells block by block, as blockMesh made them: block 0
(the lower half, y in [0,1]) then block 1, each 40 x 25 x 30 with x fastest,
then y, then z. The solver wants the whole mesh with x fastest, then y (all
50 rows), then z: three blocks Ux, Uy, Uz of float64 (src/core/fieldio.hpp).

    python3 tools/foam_to_raw.py <tutorial>/0.orig/U.gz -o case/U_foam.bin

The file can be plain or gzipped. Checked on 2026-12-11: the mean profile of
the converted field is smooth and symmetric about y = 1.
"""
import argparse
import gzip
import re
import sys

import numpy as np


def read_internal_field(path):
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rt") as f:
        text = f.read()
    m = re.search(r"internalField\s+nonuniform\s+List<vector>\s*(\d+)\s*\(", text)
    if not m:
        sys.exit("no 'internalField nonuniform List<vector>' in " + path)
    n = int(m.group(1))
    vals = re.findall(r"\(\s*([-+0-9.eE]+)\s+([-+0-9.eE]+)\s+([-+0-9.eE]+)\s*\)", text[m.end():], )
    if len(vals) < n:
        sys.exit(f"expected {n} vectors, found {len(vals)}")
    return np.array(vals[:n], dtype=np.float64)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ufile")
    ap.add_argument("-o", "--out", default="case/U_foam.bin")
    ap.add_argument("--nx", type=int, default=40)
    ap.add_argument("--ny-block", type=int, default=25, help="cells in y per block (2 blocks)")
    ap.add_argument("--nz", type=int, default=30)
    a = ap.parse_args()
    U = read_internal_field(a.ufile)
    nb = a.ny_block
    if U.shape[0] != 2 * a.nx * nb * a.nz:
        sys.exit(f"{U.shape[0]} cells, expected {2 * a.nx * nb * a.nz}")
    blocks = U.reshape(2, a.nz, nb, a.nx, 3)          # [block, k, j, i, comp]
    full = np.concatenate([blocks[0], blocks[1]], axis=1)   # [k, j (0..2nb-1), i, comp]
    out = np.ascontiguousarray(np.moveaxis(full, 3, 0))     # [comp, k, j, i]
    out.astype("<f8").tofile(a.out)
    prof = out[0].mean(axis=(0, 2))
    print(f"wrote {a.out}: {a.nx} x {2 * nb} x {a.nz} cells")
    print(f"mean Ux per row: wall {prof[0]:.4f}, centre {prof[nb - 1]:.4f} / {prof[nb]:.4f}, "
          f"top {prof[-1]:.4f}; symmetry max |U(j) - U(Ny-1-j)| = {np.abs(prof - prof[::-1]).max():.2e}")
    print(f"rms Uy {out[1].std():.4f}, rms Uz {out[2].std():.4f}")


if __name__ == "__main__":
    main()

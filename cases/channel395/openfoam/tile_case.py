#!/usr/bin/env python3
"""Replicate the stock channel case a x b times in the periodic directions x and z (T-018 benchmark sizes, ADR-0005).

The scorecard sizes (bench/eval/spec.json performance.sizes: stock [1,1], x4 [2,2], x16 [4,4]) grow the domain, not the
resolution: the physics and the cell size stay the stock ones, only the number of cells per rank grows. This script edits a
copied tutorial case in place:

  1. system/blockMeshDict: x and z vertex coordinates times a and b, the cell counts of every block times a and b;
  2. 0/<field>[.gz]: the non-uniform internalField tiled a x b in blockMesh cell order (per block: x fastest, then y, then z).
     Boundary values in the stock fields are uniform, so they are copied unchanged. A tiled field starts the large case
     from the stock turbulent field: pimpleFoam's pressure iterations depend on the flow, so a laminar start would not be
     representative for timing.

Run it after copying the tutorial and before blockMesh (run_baseline.sh does this when SIZE is set):

    python3 tile_case.py CASE_DIR --ax 4 --az 4
    python3 tile_case.py --self-test

Stdlib only. The fields must be in blockMesh order, as the tutorial's 0.orig is (T-002, check_initial_order.py).
"""
import argparse
import gzip
import re
import sys
import tempfile
from pathlib import Path

HEX = re.compile(r"(hex\s*\([\d\s]+\)\s*\()\s*(\d+)\s+(\d+)\s+(\d+)\s*(\))")
LIST = re.compile(r"internalField\s+nonuniform\s+List<(vector|scalar)>\s*(\d+)\s*\(")


def section(text, name):
    """(start, end) of the parenthesised list after `name` (e.g. 'vertices'), end exclusive of the closing ')'."""
    m = re.search(r"\b" + name + r"\s*\(", text)
    if not m:
        raise ValueError(f"no '{name}' list")
    depth, i = 1, m.end()
    while depth:
        depth += {"(": 1, ")": -1}.get(text[i], 0)
        i += 1
    return m.end(), i - 1


def blocks(text):
    """Cell counts (nx, ny, nz) of every hex block, in order."""
    return [tuple(int(g) for g in m.groups()[1:4]) for m in HEX.finditer(text)]


def scale_blockmesh(text, ax, az):
    s, e = section(text, "vertices")
    num = r"([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)"

    def vert(m):
        x, y, z = (float(g) for g in m.groups())
        return f"({x * ax:.12g} {y:.12g} {z * az:.12g})"

    verts = re.sub(r"\(\s*" + num + r"\s+" + num + r"\s+" + num + r"\s*\)", vert, text[s:e])
    text = text[:s] + verts + text[e:]
    if not blocks(text):
        raise ValueError("no hex blocks")
    return HEX.sub(lambda m: f"{m.group(1)}{int(m.group(2)) * ax} {m.group(3)} {int(m.group(4)) * az}{m.group(5)}", text)


def read_text(path):
    return (gzip.open(path, "rt") if path.suffix == ".gz" else open(path)).read()


def tile_values(vals, blks, ax, az):
    """vals: cell values in blockMesh order for blocks blks [(nx, ny, nz)]; returns the a x b tiled list."""
    out, off = [], 0
    for nx, ny, nz in blks:
        blk = vals[off:off + nx * ny * nz]
        off += nx * ny * nz
        for k in range(nz * az):
            for j in range(ny):
                row = blk[((k % nz) * ny + j) * nx:((k % nz) * ny + j) * nx + nx]
                out.extend(row * ax)
    if off != len(vals):
        raise ValueError(f"field has {len(vals)} cells, blocks have {off}")
    return out


def tile_field_text(text, blks, ax, az):
    """Returns the new text, or None if the internal field is uniform (nothing to do)."""
    m = LIST.search(text)
    if not m:
        return None
    kind, n = m.group(1), int(m.group(2))
    body = text[m.end():]
    if kind == "vector":
        items = re.findall(r"\([^()]*\)", body[: body.find(";")])[:n]
    else:
        items = body[: body.find(")")].split()[:n]
    if len(items) != n:
        raise ValueError(f"read {len(items)} of {n} {kind} values")
    # end of the list: the ')' that closes it, after the n items
    pos, depth, i = 0, 0, m.end()
    if kind == "vector":
        while pos < n:
            c = text[i]
            if c == "(":
                depth += 1
            elif c == ")":
                depth -= 1
                if depth == 0:
                    pos += 1
            i += 1
        end = text.index(")", i)
    else:
        end = text.index(")", m.end())
    new = tile_values(items, blks, ax, az)
    return text[:m.start()] + f"internalField   nonuniform List<{kind}>\n{len(new)}\n(\n" + "\n".join(new) + "\n" + text[end:]


def tile_case(case, ax, az, fields_dir="0"):
    case = Path(case)
    bm = case / "system/blockMeshDict"
    text = bm.read_text()
    blks = blocks(text)
    bm.write_text(scale_blockmesh(text, ax, az))
    done = []
    for f in sorted((case / fields_dir).iterdir()):
        if not f.is_file():
            continue
        new = tile_field_text(read_text(f), blks, ax, az)
        if new is None:
            continue
        target = f.with_suffix("") if f.suffix == ".gz" else f
        target.write_text(new)
        if f != target:
            f.unlink()
        done.append(target.name)
    print(f"tile_case: {case}: blocks {blks} -> x{ax} z{az}; tiled {', '.join(done) or 'no fields'}")
    return done


def self_test():
    bmd = """vertices
(
    (0 0 0) (4 0 0) (0 1 0) (4 1 0) (0 2 0) (4 2 0)
    (0 0 2) (4 0 2) (0 1 2) (4 1 2) (0 2 2) (4 2 2)
);
blocks
(
    hex (0 1 3 2 6 7 9 8)   (3 2 2) simpleGrading (1  10.7028 1)
    hex (2 3 5 4 8 9 11 10) (3 2 2) simpleGrading (1 -10.7028 1)
);
"""
    blks = blocks(bmd)
    assert blks == [(3, 2, 2), (3, 2, 2)], blks
    big = scale_blockmesh(bmd, 4, 2)
    assert blocks(big) == [(12, 2, 4), (12, 2, 4)], blocks(big)
    assert "(16 2 4)" in big and "(0 1 0)" in big and "10.7028" in big, big
    # cell value = "b.k.j.i" so the tiling can be checked index by index
    n = 3 * 2 * 2
    vals = [f"({b} {k}{j}{i} 0)" for b in range(2) for k in range(2) for j in range(2) for i in range(3)]
    field = (f"FoamFile {{ class volVectorField; }}\ninternalField   nonuniform List<vector> \n{2 * n}\n(\n"
             + "\n".join(vals) + "\n)\n;\nboundaryField\n{\n    bottomWall { type fixedValue; value uniform (0 0 0); }\n}\n")
    out = tile_field_text(field, blks, 4, 2)
    m = LIST.search(out)
    items = re.findall(r"\([^()]*\)", out[m.end():out.index(";", m.end())])
    assert int(m.group(2)) == len(items) == 2 * n * 8, (m.group(2), len(items))
    nx, ny, nz = 12, 2, 4
    for b in range(2):
        for k in range(nz):
            for j in range(ny):
                for i in range(nx):
                    got = items[b * nx * ny * nz + (k * ny + j) * nx + i]
                    assert got == f"({b} {k % 2}{j}{i % 3} 0)", (b, k, j, i, got)
    assert "value uniform (0 0 0)" in out and out.rstrip().endswith("}")
    sc = "internalField   nonuniform List<scalar> \n24\n(\n" + "\n".join(str(v) for v in range(24)) + "\n)\n;\n"
    o2 = tile_field_text(sc, blks, 2, 1)
    m2 = LIST.search(o2)
    v2 = o2[m2.end():o2.index(")", m2.end())].split()
    assert v2[:6] == ["0", "1", "2", "0", "1", "2"] and len(v2) == 48, v2[:8]
    assert tile_field_text("internalField   uniform 0;\n", blks, 2, 2) is None
    with tempfile.TemporaryDirectory() as t:
        c = Path(t)
        (c / "system").mkdir()
        (c / "0").mkdir()
        (c / "system/blockMeshDict").write_text(bmd)
        with gzip.open(c / "0/U.gz", "wt") as fh:
            fh.write(field)
        (c / "0/B").write_text("internalField   uniform (0 0 0 0 0 0);\n")
        assert tile_case(c, 2, 2) == ["U"] and (c / "0/U").exists() and not (c / "0/U.gz").exists()
        assert (c / "0/B").read_text().startswith("internalField   uniform")
    print("tile_case self-test: OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("case", nargs="?")
    ap.add_argument("--ax", type=int, default=1, help="copies in x")
    ap.add_argument("--az", type=int, default=1, help="copies in z")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        self_test()
        return
    if not a.case or a.ax < 1 or a.az < 1:
        ap.error("CASE and --ax, --az >= 1 are required")
    tile_case(a.case, a.ax, a.az)


if __name__ == "__main__":
    sys.exit(main())

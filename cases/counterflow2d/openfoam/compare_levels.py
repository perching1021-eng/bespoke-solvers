#!/usr/bin/env python3
"""Compare counterFlowFlame2D runs at fixed times (O-022). Standard library only.
Usage: compare_levels.py REF CASE [CASE ...] [--times 0.02,0.05,...]
Finer fields are averaged onto the coarser of the two meshes (uniform, nested), then: rms and max difference / REF's range.
Also prints each run's peak T, total heat release [W per m of depth] and flame position on the centreline (x of the T maximum)."""
import re, sys
from pathlib import Path

args = sys.argv[1:]
times = "0.01,0.02,0.05,0.1,0.2,0.5"
if "--times" in args:
    i = args.index("--times"); times = args[i + 1]; del args[i:i + 2]
times = times.split(",")
FIELDS = ("T", "CH4", "O2", "CO2", "H2O", "Ux", "Uy")


def mesh(c):
    return tuple(map(int, re.search(r"\((\d+) (\d+) 1\)", (c / "system/blockMeshDict").read_text()).groups()))


def read(c, t, name):
    s = (c / t / name).read_text()
    u = re.search(r"internalField\s+uniform ([^;(]+);", s)
    if u:  # e.g. CO2 with the chemistry off
        nx, ny = mesh(c)
        return [float(u.group(1))] * (nx * ny)
    m = re.search(r"internalField\s+nonuniform List<(\w+)>\s*\d+\s*\((.*?)\n\)", s, re.S)
    v = [float(x) for x in re.findall(r"[-+0-9.eE]+", m.group(2))]
    return v if m.group(1) == "scalar" else (v[0::3], v[1::3])


def load(c, t):
    d = {n: read(c, t, n) for n in FIELDS[:5]}
    d["Ux"], d["Uy"] = read(c, t, "U")
    d["Q"] = read(c, t, "Qdot")
    return d


def coarsen(v, m, to):
    (nx, ny), (mx, my) = m, to
    a, b = nx // mx, ny // my
    assert a * mx == nx and b * my == ny, "meshes are not nested"
    return [sum(v[(j * b + q) * nx + i * a + p] for q in range(b) for p in range(a)) / (a * b) for j in range(my) for i in range(mx)]


cases = [Path(a) for a in args]
ref = cases[0]
for t in times:
    data = {c: load(c, t) for c in cases if (c / t / "Qdot").is_file()}
    print(f"\n### t = {t} s\n| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | " + " | ".join(f"{f} rms (max)" for f in FIELDS) + " |\n|" + "---|" * (5 + len(FIELDS)))
    for c in data:
        nx, ny = mesh(c); d = data[c]; T = d["T"]
        mid = [0.5 * (T[(ny // 2 - 1) * nx + i] + T[(ny // 2) * nx + i]) for i in range(nx)]
        q = sum(d["Q"]) * (0.02 / nx) * (0.02 / ny)
        row = [c.name, f"{nx}x{ny}", f"{max(T):.2f}", f"{q:.2f}", f"{20 * (mid.index(max(mid)) + 0.5) / nx:.2f}"]
        for f in FIELDS:
            if c == ref or ref not in data:
                row.append("ref"); continue
            to = min(mesh(c), mesh(ref))
            x, y = coarsen(d[f], mesh(c), to), coarsen(data[ref][f], mesh(ref), to)
            r = max(y) - min(y) or 1.0
            e = [abs(p - s) for p, s in zip(x, y)]
            row.append(f"{(sum(v * v for v in e) / len(e)) ** 0.5 / r:.2e} ({max(e) / r:.1e})")
        print("| " + " | ".join(row) + " |")

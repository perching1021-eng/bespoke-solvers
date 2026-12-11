#!/usr/bin/env python3
"""OpenFOAM channel395 averages -> the profile CSV contract (docs/validation-protocol.md section 3), with half windows.

    python3 to_profile.py CASE --start T0 --times T1 [T2] -o OUTDIR
    python3 to_profile.py --self-test      (synthetic case with hand-computed answers; CI)

CASE is a reconstructed run of run_accuracy.sh: fieldAverage restarts after every write (restartOnOutput), so the
UMean/UPrime2Mean written at T1 average over (T0, T1] and those at T2 over (T1, T2]. With two times this writes
  OUTDIR/profile_h1.csv  window (T0, T1]        OUTDIR/profile_h2.csv  window (T1, T2]
  OUTDIR/profile.csv     window (T0, T2]: the halves combined exactly, weighted by their step counts
and with one time only OUTDIR/profile.csv. Cell centres come from CASE/0/Cy (postProcess -func writeCellCentres -time 0).

Same definitions as our solver (src/case/stats.cpp), so both codes are scored identically:
- moments are centred over x, z and t jointly: <u'u'> = plane mean of UPrime2Mean_xx + plane variance of UMean_x
  (UPrime2Mean is centred in time only; the second term is the "dispersive" part, small for long windows), etc.;
- rows are folded onto the lower wall: U, uu, vv, ww symmetric, uv antisymmetric (the lower wall's sign);
- u_tau = sqrt(mean forcing gradient * delta), from the "pressure gradient = G" lines of log.pimpleFoam (meanVelocityForce)
  over the steps in the window; u_tau_wall = sqrt(nu U_1 / y_1) from the first cell centre, for reference: the viscous part
  of the wall stress. The stock 0/nut wall BC is zeroGradient, so the wall face also carries nut_1 dU/dy; if CASE/T1/nut exists,
  the plane mean of nut over the first cell rows (both walls, instantaneous at the write time) is given as nut_wall_over_nu.
Stdlib only.
"""
from __future__ import annotations

import argparse
import gzip
import math
import re
import sys
from pathlib import Path


def read_field(path: Path):
    """internalField of a vol*Field as a list of floats (scalar) or tuples (vector/symmTensor)."""
    if not path.exists() and Path(str(path) + ".gz").exists():
        path = Path(str(path) + ".gz")
    if not path.exists():
        sys.exit(f"missing {path}")
    text = (gzip.open if path.suffix == ".gz" else open)(path, "rt").read()
    m = re.search(r"internalField\s+nonuniform\s+List<(\w+)>\s*(\d+)\s*\(", text)
    if not m:
        sys.exit(f"{path}: no non-uniform internalField (binary format is not supported)")
    kind, n = m.group(1), int(m.group(2))
    body = text[m.end():]
    if kind == "scalar":
        return [float(v) for v in body[: body.find(")")].split()[:n]]
    tuples = re.findall(r"\(([^()]*)\)", body)[:n]
    if len(tuples) != n:
        sys.exit(f"{path}: expected {n} entries, found {len(tuples)}")
    return [tuple(float(v) for v in t.split()) for t in tuples]


def rows_of(y):
    """Cells grouped into y rows (gaps > 1e-4), bottom to top: (row centres, list of cell lists)."""
    order = sorted(range(len(y)), key=lambda i: y[i])
    rows, cur, last = [], [], None
    for i in order:
        if last is not None and y[i] - last > 1e-4:
            rows.append(cur)
            cur = []
        cur.append(i)
        last = y[i]
    rows.append(cur)
    return [sum(y[i] for i in r) / len(r) for r in rows], rows


def forcing(log: Path, t0: float, t1: float):
    """Mean meanVelocityForce gradient over the steps with t0 < t <= t1, and the number of steps."""
    g, n = 0.0, 0
    for s in re.split(r"^Time = ", log.read_text(), flags=re.M)[1:]:
        t = float(s.split("\n", 1)[0].split()[0])
        if t0 + 1e-9 < t <= t1 + 1e-9:
            m = re.findall(r"pressure gradient = ([-0-9.eE+]+)", s)
            if m:
                g += float(m[-1])
                n += 1
    return (g / n if n else float("nan")), n


def combine(a, b, wa, wb):
    """Per-cell means and time-centred second moments of two windows -> those of the joined window."""
    (Ua, Ra), (Ub, Rb) = a, b
    fa, fb = wa / (wa + wb), wb / (wa + wb)
    U, R = [], []
    for ua, ra, ub, rb in zip(Ua, Ra, Ub, Rb):
        u = tuple(fa * p + fb * q for p, q in zip(ua, ub))
        da = [p - m for p, m in zip(ua, u)]
        db = [q - m for q, m in zip(ub, u)]
        pairs = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]          # symmTensor order xx xy xz yy yz zz
        R.append(tuple(fa * (ra[k] + da[i] * da[j]) + fb * (rb[k] + db[i] * db[j]) for k, (i, j) in enumerate(pairs)))
        U.append(u)
    return U, R


def profile(U, R, ys, rows):
    """Per row: U, uu, vv, ww, uv (joint x-z-t centred), then folded onto the lower wall."""
    per = []
    for r in rows:
        n = len(r)
        m = [sum(U[i][c] for i in r) / n for c in range(3)]
        cov = lambda a, b: sum((U[i][a] - m[a]) * (U[i][b] - m[b]) for i in r) / n
        rbar = [sum(R[i][k] for i in r) / n for k in range(6)]
        per.append({"U": m[0], "uu": rbar[0] + cov(0, 0), "vv": rbar[3] + cov(1, 1), "ww": rbar[5] + cov(2, 2),
                    "uv": rbar[1] + cov(0, 1)})
    ny = len(rows)
    out = []
    for j in range((ny + 1) // 2):
        jp = ny - 1 - j
        out.append({"j": j, "jp": jp, "U": 0.5 * (per[j]["U"] + per[jp]["U"]),
                    **{k: 0.5 * (per[j][k] + per[jp][k]) for k in ("uu", "vv", "ww")},
                    "uv": 0.5 * (per[j]["uv"] - per[jp]["uv"])})
    return out


def write_csv(path: Path, rows_out, ys, delta, nu, meta):
    with open(path, "w") as f:
        for k, v in meta.items():
            f.write(f"# {k}: {v}\n")
        f.write("y_over_delta,U,uu,vv,ww,uv\n")
        for r in rows_out:   # lower wall at y = 0, upper at 2 delta
            yod = 0.5 * (ys[r["j"]] + (2 * delta - ys[r["jp"]])) / delta
            f.write(f"{yod:.10e},{r['U']:.10e},{r['uu']:.10e},{r['vv']:.10e},{r['ww']:.10e},{r['uv']:.10e}\n")


def self_test():
    """Synthetic 4-row case with hand-computable answers: centring (dispersive part), folding (uv sign), combine(), u_tau."""
    import tempfile
    a, b, d, c, e, R, G = 0.10, 0.15, 0.01, 2e-4, 0.004, 1e-3, 5e-5
    ys = [0.25, 0.75, 1.25, 1.75]                       # delta = 1, two cells per row
    rowU = [a, b, b, a]
    rowUV = [c, 0.0, 0.0, -c]                           # antisymmetric: folded uv = c on the wall row
    fail = []

    def vec(vals):
        return "\n".join(f"({v[0]} {v[1]} {v[2]})" for v in vals)

    def field(kind, n, body):
        return f"FoamFile {{}}\ninternalField nonuniform List<{kind}>\n{n}\n(\n{body}\n)\n;\nboundaryField {{}}\n"

    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "constant").mkdir(); (t / "0").mkdir()
        (t / "constant" / "transportProperties").write_text("nu [0 2 -1 0 0 0 0] 2e-05;\n")
        cells = [(j, s) for j in range(4) for s in (-1, 1)]
        (t / "0" / "Cy").write_text(field("scalar", 8, "\n".join(str(ys[j]) for j, _ in cells)))
        for tname, shift in (("10", 0.0), ("20", e)):    # window 2 has every mean shifted by e
            (t / tname).mkdir()
            U = [(rowU[j] + s * d + shift, 0.0, 0.0) for j, s in cells]
            Rt = [(R, rowUV[j], 0.0, R, 0.0, R) for j, _ in cells]
            (t / tname / "UMean").write_text(field("vector", 8, vec(U)))
            (t / tname / "UPrime2Mean").write_text(field("symmTensor", 8, "\n".join("(" + " ".join(map(str, r)) + ")" for r in Rt)))
        log = "Version: test\nnProcs : 1\n" + "".join(f"Time = {k}\n\npressure gradient = {G}\n" for k in range(1, 21))
        (t / "log.pimpleFoam").write_text(log)
        out = t / "out"
        sys.argv = ["to_profile.py", str(t), "--start", "0", "--times", "10", "20", "-o", str(out)]
        main()

        def rows(name):
            txt = (out / name).read_text()
            ut = float(re.search(r"# u_tau: (\S+)", txt).group(1))
            data = [list(map(float, l.split(","))) for l in txt.splitlines() if l and not l.startswith(("#", "y_"))]
            return ut, data
        ut, h1 = rows("profile_h1.csv")
        _, full = rows("profile.csv")
        checks = [
            ("u_tau = sqrt(G delta)", ut, math.sqrt(G)),
            ("h1 U wall row", h1[0][1], a), ("h1 U centre row", h1[1][1], b),
            ("h1 uu = R + dispersive d^2", h1[0][2], R + d * d), ("h1 vv = R", h1[0][3], R),
            ("h1 uv folded keeps the lower-wall sign", h1[0][5], c), ("h1 y/delta wall row", h1[0][0], 0.25),
            ("full U = mean of the windows", full[0][1], a + e / 2),
            ("full uu adds the window spread (e/2)^2", full[0][2], R + d * d + (e / 2) ** 2),
        ]
        for what, got, want in checks:
            if abs(got - want) > 1e-9 * max(1.0, abs(want)):
                fail.append(f"{what}: got {got:.12g}, want {want:.12g}")
    print("to_profile self-test: " + ("OK" if not fail else "FAIL\n  " + "\n  ".join(fail)))
    return 1 if fail else 0


def main():
    if "--self-test" in sys.argv:
        sys.argv.remove("--self-test")
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("case")
    ap.add_argument("--start", type=float, required=True, help="T0: start of the first averaging window")
    ap.add_argument("--times", type=str, nargs="+", required=True, help="write times T1 [T2] (directory names)")
    ap.add_argument("-o", "--out", required=True)
    a = ap.parse_args()
    case, out = Path(a.case), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if len(a.times) not in (1, 2):
        ap.error("--times takes one or two write times")
    tp = (case / "constant" / "transportProperties").read_text()
    nu = float(re.search(r"^\s*nu\s+(?:\[[^\]]*\]\s*)?([0-9.eE+-]+)\s*;", tp, flags=re.M).group(1))
    ys, rows = rows_of(read_field(case / "0" / "Cy"))
    # The lower wall is at y = 0 (blockMeshDict) and the mesh is symmetric, so delta = the centreline height.
    delta = 0.5 * (ys[0] + ys[-1])
    log = case / "log.pimpleFoam"
    head = log.read_text()[:4000]
    ver = re.search(r"Version:\s*(\S+)", head)
    nproc = re.search(r"nProcs\s*:\s*(\d+)", head)
    solver = f"pimpleFoam OpenFOAM-{ver.group(1) if ver else '?'} ({case.name}, {nproc.group(1) if nproc else 1} ranks)"

    edges = [a.start] + [float(t) for t in a.times]
    wins = []
    for k, t in enumerate(a.times):
        d = case / t
        U, R = read_field(d / "UMean"), read_field(d / "UPrime2Mean")
        g, nsteps = forcing(log, edges[k], edges[k + 1])
        nutw = None
        if (d / "nut").exists() or (d / "nut.gz").exists():
            nut = read_field(d / "nut")
            first = rows[0] + rows[-1]
            nutw = sum(nut[i] for i in first) / len(first) / nu
        wins.append({"U": U, "R": R, "g": g, "n": nsteps, "t0": edges[k], "t1": edges[k + 1], "nutw": nutw})

    def emit(name, U, R, g, nsteps, t0, t1, label, nutw=None):
        prof = profile(U, R, ys, rows)
        ut = math.sqrt(g * delta) if g > 0 else float("nan")
        utw = math.sqrt(abs(nu * prof[0]["U"] / ys[0]))
        meta = {"case": "channel395", "solver": solver, "nu": f"{nu:.10g}", "delta": f"{delta:.10g}",
                "u_tau": f"{ut:.10g}   (mean meanVelocityForce gradient G: u_tau^2 = G delta)",
                "u_tau_wall": f"{utw:.10g}   (nu dU/dy from the first cell centre; viscous part of the wall stress only)",
                "averaging": f"t0={t0:.6f}, t1={t1:.6f}, samples={nsteps}, steps={nsteps}",
                "window": label,
                "columns": "y_over_delta folded; U, uu, vv, ww, uv centred over x, z, t; simulation units"}
        if nutw is not None:
            meta["nut_wall_over_nu"] = f"{nutw:.4g}   (first cell rows, instantaneous at the write time(s); wall BC zeroGradient)"
        write_csv(out / name, prof, ys, delta, nu, meta)
        print(f"wrote {out / name}: t {t0:g}-{t1:g}, {nsteps} steps, u_tau {ut:.6f} (wall, viscous: {utw:.6f}, "
              f"rel. gap {utw / ut - 1:+.1e}), Re_tau {ut * delta / nu:.2f}"
              + (f", nut_1/nu {nutw:.2g}" if nutw is not None else ""))

    if len(wins) == 1:
        w = wins[0]
        emit("profile.csv", w["U"], w["R"], w["g"], w["n"], w["t0"], w["t1"], "full", w["nutw"])
        return 0
    w1, w2 = wins
    emit("profile_h1.csv", w1["U"], w1["R"], w1["g"], w1["n"], w1["t0"], w1["t1"], "first half", w1["nutw"])
    emit("profile_h2.csv", w2["U"], w2["R"], w2["g"], w2["n"], w2["t0"], w2["t1"], "second half", w2["nutw"])
    U, R = combine((w1["U"], w1["R"]), (w2["U"], w2["R"]), w1["n"], w2["n"])
    g = (w1["g"] * w1["n"] + w2["g"] * w2["n"]) / (w1["n"] + w2["n"])
    nutw = None if None in (w1["nutw"], w2["nutw"]) else 0.5 * (w1["nutw"] + w2["nutw"])
    emit("profile.csv", U, R, g, w1["n"] + w2["n"], w1["t0"], w2["t1"], "full", nutw)
    return 0


if __name__ == "__main__":
    sys.exit(main())

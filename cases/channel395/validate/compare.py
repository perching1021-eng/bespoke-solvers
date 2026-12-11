#!/usr/bin/env python3
"""Compare channel-flow profiles against the MKM Re_tau=395 DNS.

Input contract: docs/validation-protocol.md section 3. Stdlib only; matplotlib optional (plots).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tempfile
from pathlib import Path

QUANTS = ["U+", "urms+", "vrms+", "wrms+", "uv+"]
MEANS_FALLBACK = {"y": 0, "y+": 1, "U": 2}
STRESS_FALLBACK = {"y": 0, "y+": 1, "uu": 2, "vv": 3, "ww": 4, "uv": 5}


# ------------------------------------------------------------------ parsing
def _is_number_row(line: str) -> bool:
    parts = line.replace(",", " ").split()
    if not parts:
        return False
    try:
        [float(p) for p in parts]
        return True
    except ValueError:
        return False


def read_table(path: Path):
    """Returns (header_names or None, rows). Comment lines are anything non-numeric."""
    header, rows, last_comment = None, [], None
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line:
            continue
        if _is_number_row(line):
            if header is None and last_comment is not None:
                header = last_comment
            rows.append([float(p) for p in line.replace(",", " ").split()])
        else:
            last_comment = line.lstrip("%#").strip()
    names = header.split() if header else None
    return names, rows


def _col(names, wanted, fallback_idx, ncols, label):
    if names and len(names) == ncols:
        low = [n.lower() for n in names]
        for w in wanted:
            if w.lower() in low:
                return low.index(w.lower()), f"{label}<-'{names[low.index(w.lower())]}'"
    return fallback_idx, f"{label}<-col{fallback_idx} (fallback)"


def load_mkm(refdir: Path):
    mn, mrows = read_table(refdir / "chan395.means")
    sn, srows = read_table(refdir / "chan395.reystress")
    if not mrows or not srows:
        raise SystemExit(f"no data rows in {refdir}")
    log = []
    iy, s = _col(mn, ["y", "y/delta", "y/h"], 0, len(mrows[0]), "y"); log.append(s)
    iyp, s = _col(mn, ["y+", "yplus"], 1, len(mrows[0]), "y+"); log.append(s)
    iu, s = _col(mn, ["Umean", "U", "U+"], 2, len(mrows[0]), "U+"); log.append(s)
    cols = {}
    for key, wanted in [("uu", ["R_uu", "uu", "u'u'"]), ("vv", ["R_vv", "vv"]),
                        ("ww", ["R_ww", "ww"]), ("uv", ["R_uv", "uv"])]:
        cols[key], s = _col(sn, wanted, STRESS_FALLBACK[key], len(srows[0]), key); log.append(s)
    if len(mrows) != len(srows):
        raise SystemExit("means and reystress have different row counts")
    ref = {"y": [r[iy] for r in mrows], "y+": [r[iyp] for r in mrows], "U+": [r[iu] for r in mrows],
           "urms+": [math.sqrt(max(r[cols["uu"]], 0)) for r in srows],
           "vrms+": [math.sqrt(max(r[cols["vv"]], 0)) for r in srows],
           "wrms+": [math.sqrt(max(r[cols["ww"]], 0)) for r in srows],
           "uv+": [r[cols["uv"]] for r in srows]}
    return ref, log


def load_profile(path: Path):
    meta, names, rows = {}, None, []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            if ":" in line:
                k, v = line[1:].split(":", 1)
                meta[k.strip()] = v.strip().split()[0] if v.strip() else ""
            continue
        if names is None and not _is_number_row(line):
            names = [n.strip() for n in line.split(",")]
            continue
        rows.append([float(x) for x in line.split(",")])
    need = ["y_over_delta", "U", "uu", "vv", "ww", "uv"]
    if names is None or any(n not in names for n in need):
        raise SystemExit(f"{path}: header must contain {need}, got {names}")
    data = {n: [r[names.index(n)] for r in rows] for n in need}
    order = sorted(range(len(rows)), key=lambda i: data["y_over_delta"][i])
    data = {k: [v[i] for i in order] for k, v in data.items()}
    if "nu" not in meta:
        raise SystemExit(f"{path}: missing '# nu: <value>' header")
    return meta, data


# ------------------------------------------------------------------ physics
def wall_units(meta, d):
    nu = float(meta["nu"])
    delta = float(meta.get("delta", 1.0))
    note = ""
    if meta.get("u_tau"):
        ut = float(meta["u_tau"])
    else:
        y1 = d["y_over_delta"][0] * delta
        ut = math.sqrt(nu * d["U"][0] / y1)
        y1p = y1 * ut / nu
        note = f"u_tau estimated from first point (y1+ = {y1p:.2f}{'; >1, biased!' if y1p > 1 else ''})"
    out = {"y": d["y_over_delta"], "y+": [y * delta * ut / nu for y in d["y_over_delta"]],
           "U+": [u / ut for u in d["U"]],
           "urms+": [math.sqrt(max(x, 0)) / ut for x in d["uu"]],
           "vrms+": [math.sqrt(max(x, 0)) / ut for x in d["vv"]],
           "wrms+": [math.sqrt(max(x, 0)) / ut for x in d["ww"]],
           "uv+": [x / ut ** 2 for x in d["uv"]]}
    return out, ut, ut * delta / nu, note


def interp(xs, ys, x):
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    lo, hi = 0, len(xs) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if xs[mid] <= x:
            lo = mid
        else:
            hi = mid
    t = (x - xs[lo]) / (xs[hi] - xs[lo])
    return ys[lo] + t * (ys[hi] - ys[lo])


def errors(ref, sim):
    ylo, yhi = sim["y"][0], sim["y"][-1]
    idx = [i for i, y in enumerate(ref["y"]) if ylo <= y <= yhi]
    ys = [ref["y"][i] for i in idx]
    w = [0.0] * len(ys)
    for k in range(len(ys) - 1):
        h = ys[k + 1] - ys[k]
        w[k] += h / 2
        w[k + 1] += h / 2
    out = {}
    for q in QUANTS:
        r = [ref[q][i] for i in idx]
        s = [interp(sim["y"], sim[q], y) for y in ys]
        num = sum(wi * (a - b) ** 2 for wi, a, b in zip(w, s, r))
        den = sum(wi * b ** 2 for wi, b in zip(w, r))
        out[q] = math.sqrt(num / den) if den > 0 else float("nan")
    ip = max(range(len(sim["urms+"])), key=lambda i: sim["urms+"][i])
    out["urms+_peak"] = sim["urms+"][ip]
    out["urms+_peak_y+"] = sim["y+"][ip]
    out["y_range_compared"] = [ys[0], ys[-1]] if ys else None
    return out


def run_compare(refdir, sims, labels, outdir):
    ref, maplog = load_mkm(Path(refdir))
    print("DNS column mapping: " + ", ".join(maplog))
    re_dns = ref["y+"][-1] / ref["y"][-1] if ref["y"][-1] else float("nan")
    results = {"reference": {"dir": str(refdir), "Re_tau": re_dns}, "runs": {}}
    curves = []
    for path, label in zip(sims, labels):
        meta, d = load_profile(Path(path))
        sim, ut, re_tau, note = wall_units(meta, d)
        e = errors(ref, sim)
        e.update({"u_tau": ut, "Re_tau": re_tau, "Re_tau_rel_err": abs(re_tau - 395) / 395, "note": note,
                  "file": str(path), "meta": meta})
        results["runs"][label] = e
        curves.append((label, sim))
        if note:
            print(f"[{label}] {note}")
    hdr = f"{'metric':<16}" + "".join(f"{l:>14}" for l in labels)
    print(hdr + "\n" + "-" * len(hdr))
    for k in QUANTS + ["urms+_peak", "urms+_peak_y+", "Re_tau", "Re_tau_rel_err"]:
        print(f"{('eps_' + k) if k in QUANTS else k:<16}" + "".join(f"{results['runs'][l][k]:>14.4f}" for l in labels))
    print(f"(DNS Re_tau from file: {re_dns:.2f})")
    if outdir:
        od = Path(outdir)
        od.mkdir(parents=True, exist_ok=True)
        (od / "errors.json").write_text(json.dumps(results, indent=2))
        try:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
            fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
            ax[0].semilogx(ref["y+"][1:], ref["U+"][1:], "k-", lw=2, label="DNS (MKM)")
            for q, ls in [("urms+", "-"), ("vrms+", "--"), ("wrms+", ":")]:
                ax[1].plot(ref["y+"], ref[q], "k" + ls, lw=2, label=f"DNS {q}")
            ax[2].plot(ref["y+"], ref["uv+"], "k-", lw=2, label="DNS")
            for label, sim in curves:
                ax[0].semilogx(sim["y+"], sim["U+"], "o", ms=3, label=label)
                for q, ls in [("urms+", "-"), ("vrms+", "--"), ("wrms+", ":")]:
                    ax[1].plot(sim["y+"], sim[q], ls, label=f"{label} {q}")
                ax[2].plot(sim["y+"], sim["uv+"], "o", ms=3, label=label)
            for a, t in zip(ax, ["U+", "rms+", "uv+"]):
                a.set_xlabel("y+"); a.set_title(t); a.legend(fontsize=7)
            fig.tight_layout()
            fig.savefig(od / "profiles.png", dpi=130)
        except ImportError:
            print("(matplotlib not available: no plots)")
        print(f"wrote {od}/errors.json")
    return results


# ------------------------------------------------------------------ self tests
def _reichardt(yp):
    k = 0.41
    return (1 / k) * math.log(1 + k * yp) + 7.8 * (1 - math.exp(-yp / 11) - (yp / 11) * math.exp(-yp / 3))


def _fake_stress(yp, ret):
    uu = (2.7 * (yp / 15) * math.exp(1 - yp / 15)) ** 2 + 0.3
    vv = (0.8 * (1 - math.exp(-yp / 30))) ** 2
    ww = (1.1 * (1 - math.exp(-yp / 12))) ** 2
    uv = -(1 - yp / ret) * (1 - math.exp(-yp / 25))
    return uu, vv, ww, uv


def self_test():
    ret, nu, delta = 392.24, 2e-5, 1.0
    ut = ret * nu / delta
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        ys = [0.5 * (1 - math.cos(math.pi * j / 128)) for j in range(129)]   # 0..1, clustered at wall
        with open(td / "chan395.means", "w") as f:
            f.write("% synthetic test file\n%  y          y+          Umean       dUmean/dy   Wmean       dWmean/dy   Pmean\n")
            for y in ys:
                f.write(f"{y:.6e} {y*ret:.6e} {_reichardt(y*ret):.6e} 0 0 0 0\n")
        with open(td / "chan395.reystress", "w") as f:
            f.write("%  y          y+          R_uu        R_vv        R_ww        R_uv        R_uw        R_vw\n")
            for y in ys:
                f.write("{:.6e} {:.6e} {:.6e} {:.6e} {:.6e} {:.6e} 0 0\n".format(y, y*ret, *_fake_stress(y*ret, ret)))

        def write_sim(path, scaleU=1.0, give_ut=True):
            with open(path, "w") as f:
                f.write(f"# case: channel395\n# solver: synthetic\n# nu: {nu}\n# delta: {delta}\n")
                if give_ut:
                    f.write(f"# u_tau: {ut}\n")
                f.write("y_over_delta,U,uu,vv,ww,uv\n")
                for j in range(1, 60):
                    y = (j / 60) ** 1.7       # different points than the reference
                    yp = y * ret
                    uu, vv, ww, uv = _fake_stress(yp, ret)
                    f.write(f"{y},{scaleU*_reichardt(yp)*ut},{uu*ut**2},{vv*ut**2},{ww*ut**2},{uv*ut**2}\n")
        write_sim(td / "exact.csv")
        write_sim(td / "plus2.csv", scaleU=1.02)
        write_sim(td / "noutau.csv", give_ut=False)
        res = run_compare(td, [td / "exact.csv", td / "plus2.csv", td / "noutau.csv"],
                          ["exact", "plus2", "noutau"], td / "out")
        r = res["runs"]
        assert all(r["exact"][q] < 5e-3 for q in QUANTS), r["exact"]
        assert abs(r["plus2"]["U+"] - 0.02) < 3e-3, r["plus2"]["U+"]
        assert abs(r["exact"]["Re_tau"] - ret) < 1e-6
        assert abs(r["noutau"]["Re_tau"] - ret) / ret < 0.2, r["noutau"]["Re_tau"]
        assert (td / "out" / "errors.json").exists()
    print("SELF-TEST PASSED")


def self_test_real(refdir):
    ref, log = load_mkm(Path(refdir))
    print("mapping:", ", ".join(log))
    ret = ref["y+"][-1] / ref["y"][-1]
    i100 = min(range(len(ref["y+"])), key=lambda i: abs(ref["y+"][i] - 100))
    ip = max(range(len(ref["urms+"])), key=lambda i: ref["urms+"][i])
    checks = [("Re_tau in [380, 410]", 380 <= ret <= 410, ret),
              ("y/delta spans ~[0,1]", ref["y"][0] < 0.01 and 0.95 < ref["y"][-1] <= 1.01, (ref["y"][0], ref["y"][-1])),
              ("U+(y+~100) in [14, 19]", 14 <= ref["U+"][i100] <= 19, ref["U+"][i100]),
              ("urms+ peak in [2.4, 3.1]", 2.4 <= ref["urms+"][ip] <= 3.1, ref["urms+"][ip]),
              ("urms+ peak at y+ in [8, 25]", 8 <= ref["y+"][ip] <= 25, ref["y+"][ip]),
              ("min uv+ in [-1.0, -0.6]", -1.0 <= min(ref["uv+"]) <= -0.6, min(ref["uv+"]))]
    ok = True
    for name, c, val in checks:
        print(f"  {'ok  ' if c else 'FAIL'} {name}: {val}")
        ok &= c
    print("REAL-DATA CHECK " + ("PASSED" if ok else "FAILED -- fix the column mapping"))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ref", default=str(Path(__file__).resolve().parents[1] / "reference" / "data"))
    ap.add_argument("--sim", action="append", default=[])
    ap.add_argument("--label", action="append", default=[])
    ap.add_argument("--out")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--self-test-real", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        self_test()
        return 0
    if a.self_test_real:
        return self_test_real(a.ref)
    if not a.sim:
        ap.error("--sim required")
    labels = a.label + [Path(s).stem for s in a.sim[len(a.label):]]
    run_compare(a.ref, a.sim, labels, a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())

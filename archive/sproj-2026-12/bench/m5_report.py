#!/usr/bin/env python3
"""M5 report: strong and weak scaling of channel395 vs pimpleFoam, from the
folders written by bench/m5_series.sh (run_c395.sh and run_strong.sh).

    python3 bench/m5_report.py [results] [-o results/m5-<date>]

For each code and mesh it takes the newest folder of each kind; the 8-rank
points come from the CORES=all series (4 P-cores + 4 E-cores), the others from
P-cores only. Time per step: channel395 = wall time of the step (max over
ranks, MPI_Wtime); pimpleFoam = CPU time per step of rank 0 (ExecutionTime,
via parse_logs.py, warm-up 10 steps, last step dropped). With MPI busy-polling
the two agree; parse_logs.py flags runs where they do not.
Writes summary.md and scaling.png.
"""
import argparse
import csv
import glob
import os
import re
import statistics as st
import subprocess
import sys

import numpy as np

BLUE, AQUA, GRAY, INK, INK2 = "#257de0", "#00b894", "#9c9c9c", "#1f1f1f", "#5c5c5c"
STRONG = {"1": "60k", "2.5": "0.93M"}
WEAK = [(1, "1"), (2, "1.26"), (4, "1.5874"), (8, "2")]


def newest(pattern):
    c = sorted(glob.glob(pattern))
    return c[-1] if c else None


def c395_times(folder):
    """{ranks: (best ms, mean ms, parts)} from run_c395.sh logs."""
    rows = {}
    for p in glob.glob(os.path.join(folder, "log.n*.r*")):
        n = int(re.search(r"log\.n(\d+)\.r", p).group(1))
        t = re.search(r"time per step: ([0-9.]+) ms\s+\(rhs ([0-9.]+), pressure solve ([0-9.]+), halos ([0-9.]+), "
                      r"nu_t ([0-9.]+), update ([0-9.]+)", open(p).read())
        if t:
            rows.setdefault(n, []).append([float(x) for x in t.groups()])
    return {n: (min(r[0] for r in v), st.mean(r[0] for r in v), min(v, key=lambda r: r[0])[1:]) for n, v in rows.items()}


def c395_cells(folder):
    return int(re.search(r"cells=(\d+)", open(os.path.join(folder, "run.info")).read()).group(1))


def c395_comm(folder):
    p = sorted(glob.glob(os.path.join(folder, "log.n*.r1")))
    out = {}
    for f in p:
        n = int(re.search(r"log\.n(\d+)\.r", f).group(1))
        m = re.search(r"per step, rank 0: ([0-9.]+) halo exchanges, ([0-9.]+) messages, ([0-9.]+) kB sent in halos; "
                      r"([0-9.]+) all-to-alls \(([0-9.]+) kB\); ([0-9.]+) global reductions", open(f).read())
        if m:
            out[n] = [float(x) for x in m.groups()]
    return out


def foam_times(folder):
    """{ranks: (best s, p iterations per step)} via parse_logs.py's summary.csv."""
    here = os.path.dirname(os.path.abspath(__file__))
    subprocess.run([sys.executable, os.path.join(here, "parse_logs.py"), folder], capture_output=True)
    f = os.path.join(folder, "summary.csv")
    if not os.path.exists(f):
        return {}
    out = {}
    for r in csv.DictReader(open(f)):
        it = r.get("p_iters_per_step", "")
        out[int(r["ranks"])] = (float(r["t_step_cpu_s"]), float(it) if it not in ("", "nan") else float("nan"))
    return out


def foam_cells(folder):
    info = os.path.join(folder, "benchcase.info")
    if os.path.exists(info):
        m = re.search(r"nCells=(\d+)", open(info).read())
        if m:
            return int(m.group(1))
    return None


def merged(kind, f, res):
    """Times for one code and mesh: P-core series plus the 8-rank (P+E) series."""
    if kind == "c395":
        dirs = sorted(glob.glob(os.path.join(res, f"c395-strong-f{f}-*")))
        get = lambda d: {n: v[0] / 1e3 for n, v in c395_times(d).items()}
    else:
        dirs = sorted(d for d in glob.glob(os.path.join(res, f"strong-channel-f{f}-dev-*"))
                      if not glob.glob(os.path.join(d, "mpicount.*")))
        get = lambda d: {n: v[0] for n, v in foam_times(d).items()}
    t = {}
    for d in dirs:   # newest wins
        t.update(get(d))
    return t, dirs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    here = os.path.dirname(os.path.abspath(__file__))
    ap.add_argument("results", nargs="?", default=os.path.join(here, "..", "results"))
    ap.add_argument("-o", "--out", default=None)
    a = ap.parse_args()
    res = a.results
    import datetime
    out = a.out or os.path.join(res, "m5-" + datetime.date.today().isoformat())
    os.makedirs(out, exist_ok=True)

    md = ["# M5: channel395 vs pimpleFoam, time per step and scaling", "",
          "Laptop i5-12450H (4 P-cores + 4 E-cores), OpenMPI, ranks pinned to cores. 1–4 ranks: P-cores only; "
          "8 ranks: all 8 cores (P + E). Both codes run the same mesh with the same $\\Delta t$ (CFL kept). "
          "pimpleFoam starts from developed turbulence; channel395's cost does not depend on the flow. "
          "Times per step are the best of 2 repeats.", ""]
    strong = {}
    for f, name in STRONG.items():
        tc, dc = merged("c395", f, res)
        tf, df = merged("foam", f, res)
        strong[name] = (tc, tf)
        cells = c395_cells(dc[0]) if dc else None
        fcells = foam_cells(df[0]) if df else None
        md += [f"## Strong scaling, {name} cells", "",
               f"Mesh: channel395 {cells} cells, pimpleFoam {fcells} cells.", "",
               "| ranks | channel395 ms/step | speedup | efficiency | pimpleFoam ms/step | speedup | efficiency | pimpleFoam / channel395 |",
               "|---|---|---|---|---|---|---|---|"]
        for n in sorted(set(tc) | set(tf)):
            c, p = tc.get(n), tf.get(n)
            cs = f"{tc[1] / c:.2f} | {tc[1] / c / n:.2f}" if c and 1 in tc else "– | –"
            ps = f"{tf[1] / p:.2f} | {tf[1] / p / n:.2f}" if p and 1 in tf else "– | –"
            md.append(f"| {n}{' (P+E)' if n > 4 else ''} | {c * 1e3:.2f} | {cs} | " if c else f"| {n} | – | – | – | ")
            md[-1] += (f"{p * 1e3:.1f} | {ps} | " if p else "– | – | – | ") + (f"{p / c:.1f}× |" if c and p else "– |")
        if dc:
            parts = {}
            for d in dc:
                parts.update(c395_times(d))
            md += ["", "channel395, where the time goes (ms per step, best run):", "",
                   "| ranks | rhs (convection + stress) | pressure solve | halos | WALE | update |", "|---|---|---|---|---|---|"]
            for n in sorted(parts):
                md.append(f"| {n} | " + " | ".join(f"{x:.2f}" for x in parts[n][2]) + " |")
            comm = {}
            for d in dc:
                comm.update(c395_comm(d))
            if comm:
                md += ["", "channel395 communication per step (rank 0, from its own counters):", "",
                       "| ranks | halo exchanges | messages | halo kB | all-to-alls | all-to-all kB | global reductions |",
                       "|---|---|---|---|---|---|---|"]
                for n in sorted(comm):
                    md.append(f"| {n} | " + " | ".join(f"{x:g}" for x in comm[n]) + " |")
        if df:
            it = {n: v[1] for d in df for n, v in foam_times(d).items()}
            md += ["", "pimpleFoam pressure iterations per step (GAMG, both PISO correctors): " +
                   ", ".join(f"{n} ranks: {it[n]:.0f}" for n in sorted(it)), ""]

    # Weak scaling.
    wc, wf = {}, {}
    for n, f in WEAK:
        if n == 1:
            wc[1] = strong["60k"][0].get(1)
            wf[1] = strong["60k"][1].get(1)
            continue
        d = newest(os.path.join(res, f"c395-weak-f{f}-*"))
        if d:
            v = c395_times(d).get(n)
            wc[n] = v[0] / 1e3 if v else None
        dirs = sorted(glob.glob(os.path.join(res, f"strong-channel-f{f}-dev-*")))
        for d in dirs:
            v = foam_times(d).get(n)
            if v:
                wf[n] = v[0]
    md += ["## Weak scaling, ~60k cells per rank", "",
           "Mesh refined by $P^{1/3}$ per direction for $P$ ranks (rounded as blockMesh does). Ideal: constant time per step.", "",
           "| ranks | channel395 ms/step | efficiency | pimpleFoam ms/step | efficiency |", "|---|---|---|---|---|"]
    for n, _ in WEAK:
        c, p = wc.get(n), wf.get(n)
        md.append(f"| {n}{' (P+E)' if n > 4 else ''} | " +
                  (f"{c * 1e3:.2f} | {wc[1] / c:.2f} | " if c and wc.get(1) else "– | – | ") +
                  (f"{p * 1e3:.1f} | {wf[1] / p:.2f} |" if p and wf.get(1) else "– | – |"))

    # MPI counts of pimpleFoam.
    mc = [d for d in sorted(glob.glob(os.path.join(res, "strong-channel-f1-dev-*"))) if glob.glob(os.path.join(d, "mpicount.*"))]
    def counts(d):
        tot = {}
        for f in glob.glob(os.path.join(d, "mpicount.*", "mpicount.0.tsv")):
            for r in csv.DictReader(open(f), delimiter="\t"):
                tot[r["call"]] = (int(r["count"]), int(r["bytes"]))
        steps = int(re.search(r"nsteps=(\d+)", open(os.path.join(d, "benchcase.info")).read()).group(1))
        return steps, tot
    runs = sorted((counts(d) for d in mc), key=lambda r: r[0])
    if len(runs) >= 2 and runs[0][0] != runs[-1][0]:
        (s0, a0), (s1, a1) = runs[0], runs[-1]
        per = {k: ((a1[k][0] - a0.get(k, (0, 0))[0]) / (s1 - s0), (a1[k][1] - a0.get(k, (0, 0))[1]) / (s1 - s0))
               for k in a1}
        top = sorted(((k, v) for k, v in per.items() if v[0] > 0.05), key=lambda kv: -kv[1][0])
        md += ["", f"## pimpleFoam MPI calls per step (rank 0, 60k cells, 4 ranks)", "",
               f"Difference of a {s1}-step and a {s0}-step run, divided by {s1 - s0}: start-up calls cancel. "
               "channel395's counts are in the tables above (same rank 0, same layout).", "",
               "| call | per step | kB sent per step |", "|---|---|---|"]
        md += [f"| {k} | {v[0]:.1f} | {v[1] / 1e3:.1f} |" for k, v in top]
    text = "\n".join(md) + "\n"
    open(os.path.join(out, "summary.md"), "w").write(text)
    print(text)

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": GRAY, "axes.labelcolor": INK, "xtick.color": INK2,
                         "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False})
    fig, axs = plt.subplots(1, 3, figsize=(11, 3.8), constrained_layout=True)
    for ax, name in zip(axs[:2], STRONG.values()):
        tc, tf = strong[name]
        for t, col, lab, mk in ((tf, AQUA, "pimpleFoam", "s"), (tc, BLUE, "channel395", "o")):
            ns = sorted(t)
            if not ns:
                continue
            y = [t[n] * 1e3 for n in ns]
            ax.plot(ns, y, color=col, lw=2, marker=mk, ms=5, mec="white", mew=0.8, label=lab)
            if 1 in t:
                ax.plot(ns, [t[1] * 1e3 / n for n in ns], color=col, lw=1, ls=":", alpha=0.8)
            ax.annotate(lab, (ns[-1], y[-1]), xytext=(6, 0), textcoords="offset points", va="center", color=INK, fontsize=8)
        ax.set_xscale("log", base=2)
        ax.set_yscale("log")
        ax.set_xticks([1, 2, 4, 8], ["1", "2", "4", "8\n(P+E)"])
        ax.set_xlim(0.8, 14)
        ax.set_xlabel("ranks")
        ax.set_ylabel("ms per step")
        ax.grid(True, which="major", color="#e6e6e6", lw=0.6)
        ax.set_title(f"Strong scaling, {name} cells", loc="left", color=INK)
    ax = axs[2]
    for t, col, lab, mk in ((wf, AQUA, "pimpleFoam", "s"), (wc, BLUE, "channel395", "o")):
        ns = [n for n, _ in WEAK if t.get(n)]
        if not ns or not t.get(1):
            continue
        y = [t[1] / t[n] for n in ns]
        ax.plot(ns, y, color=col, lw=2, marker=mk, ms=5, mec="white", mew=0.8)
        ax.annotate(lab, (ns[-1], y[-1]), xytext=(6, 0), textcoords="offset points", va="center", color=INK, fontsize=8)
    ax.axhline(1, color=GRAY, lw=1, ls="--")
    ax.set_xscale("log", base=2)
    ax.set_xticks([1, 2, 4, 8], ["1", "2", "4", "8\n(P+E)"])
    ax.set_xlim(0.8, 14)
    ax.set_ylim(0, 1.15)
    ax.set_xlabel("ranks (60k cells each)")
    ax.set_ylabel("weak-scaling efficiency")
    ax.grid(True, color="#e6e6e6", lw=0.6)
    ax.set_title("Weak scaling", loc="left", color=INK)
    axs[0].text(0.03, 0.04, "dotted: ideal (time / ranks)", transform=axs[0].transAxes, color=INK2, fontsize=7)
    fig.savefig(os.path.join(out, "scaling.png"), dpi=150)
    print("wrote", os.path.join(out, "scaling.png"))


if __name__ == "__main__":
    main()

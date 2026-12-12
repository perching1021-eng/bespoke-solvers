#!/usr/bin/env python3
"""End-of-step divergence time series from channel395 logs (log line with max|div| and rms|div|, A-012 follow-up).

Non-dimensional: |div U| * delta / U_b, with delta = 1 (half height) and U_b the logged bulk velocity.
Usage: div_series.py OUT.csv RUN_DIR...   (each RUN_DIR has log.txt; the run name is the dir name)
Prints, per run: points, step range, max and median of max|div|, rms|div| mean over the first and second half of the window,
and the least-squares slope of rms|div| against time expressed as the relative change over the whole window."""
import sys
from pathlib import Path
from statistics import median, mean


def series(d):
    rows = []
    for l in (Path(d) / "log.txt").read_text().splitlines():
        if "INFO ]" not in l:
            continue
        p = l.split("INFO ]")[1].split()
        if len(p) != 10:
            continue
        try:
            step, t, b, mx, rm = int(p[0]), float(p[1]), float(p[3]), float(p[7]), float(p[8])
        except ValueError:
            continue
        rows.append((step, t, mx / b, rm / b))
    return rows


def slope(x, y):
    mx, my = mean(x), mean(y)
    return sum((a - mx) * (c - my) for a, c in zip(x, y)) / sum((a - mx) ** 2 for a in x)


out, dirs = sys.argv[1], sys.argv[2:]
with open(out, "w") as f:
    f.write("run,step,time,maxdiv_nd,rmsdiv_nd\n")
    print("| run | points | steps | max of max | median max | rms mean, 1st half | rms mean, 2nd half | rms drift over window (LSQ) |")
    print("|---|---|---|---|---|---|---|---|")
    for d in dirs:
        name = Path(d).name
        r = series(d)
        for s, t, a, b in r:
            f.write(f"{name},{s},{t:.4f},{a:.4e},{b:.4e}\n")
        h = len(r) // 2
        rm = [x[3] for x in r]
        tt = [x[1] for x in r]
        drift = slope(tt, rm) * (tt[-1] - tt[0]) / mean(rm)
        print(f"| {name} | {len(r)} | {r[0][0]}-{r[-1][0]} | {max(x[2] for x in r):.2e} | {median(x[2] for x in r):.2e} | "
              f"{mean(rm[:h]):.2e} | {mean(rm[h:]):.2e} | {100 * drift:+.1f} % |")

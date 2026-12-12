#!/usr/bin/env python3
"""A-012 spread check: is mg tol 1e-1's eps shifted from FFT's, or is the difference run-to-run (chaotic) spread?
Every run starts from the same scorecard restart and averages over the same window (o009-ours-60x76x90-v1's). The samples per solver
are the independent full-window runs (different rank counts, so different round-off, so different trajectories).
Usage (repo root): spread.py   -- reads the errors.json files listed below, prints per-quantity means, sample std, and Welch's t."""
import json, math
from pathlib import Path
from statistics import mean, stdev

C = Path(".collab/coord/runs")
def ej(path, name):
    j = json.loads(Path(path).read_text())
    return j["runs"][name]

FFT = {
    "v1 (np 4, laptop, 397a509)": (C / "2026-12-12-aniruddh-o009-ours-60x76x90-v1/errors.json", "sim"),
    "job 310 (np 3, d1)": ("results/a012-div/fft/errors.json/errors.json", "fft"),
    "job 302 (np 6, lab-2)": ("results/a012-spread-fft/fft-np6/errors.json/errors.json", "fft-np6"),
    "job 302 (np 2, lab-2)": ("results/a012-spread-fft/fft-np2/errors.json/errors.json", "fft-np2"),
}
MG = {
    "acc2 tol1e-1 (np 5, d1)": (C / "2026-12-12-aniruddh-a012-acc2-m60x76x90-lab-12900k/mg2-tol1e-1-errors.json", "mg2-tol1e-1"),
    "acc2 fix1 (np 3, d1)": (C / "2026-12-12-aniruddh-a012-acc2-m60x76x90-lab-12900k/mg2-fix1-errors.json", "mg2-fix1"),
    "job 311 (np 6, d1)": ("results/a012-spread-mg/mg-np6/errors.json/errors.json", "mg-np6"),
    "job 311 (np 2, d1)": ("results/a012-spread-mg/mg-np2/errors.json/errors.json", "mg-np2"),
}
Q = ["U+", "urms+", "vrms+", "wrms+", "uv+", "Re_tau"]
data = {}
for lab, runs in (("fft", FFT), ("mg", MG)):
    data[lab] = {}
    for k, (p, n) in runs.items():
        try:
            data[lab][k] = ej(p, n)
        except (OSError, KeyError, json.JSONDecodeError) as e:
            print(f"skip {k}: {e}")
print("| run | " + " | ".join(Q) + " |")
print("|---|" + "---|" * len(Q))
for lab in data:
    for k, r in data[lab].items():
        print(f"| {lab}: {k} | " + " | ".join(f"{r[q]:.4f}" if q != "Re_tau" else f"{r[q]:.1f}" for q in Q) + " |")
print()
print("| q | fft mean ± sd (n) | mg mean ± sd (n) | mg − fft | Welch t |")
print("|---|---|---|---|---|")
for q in Q:
    a = [r[q] for r in data["fft"].values()]; b = [r[q] for r in data["mg"].values()]
    if len(a) < 2 or len(b) < 2:
        continue
    ma, mb, sa, sb = mean(a), mean(b), stdev(a), stdev(b)
    t = (mb - ma) / math.sqrt(sa ** 2 / len(a) + sb ** 2 / len(b))
    f = (lambda v: f"{v:.1f}") if q == "Re_tau" else (lambda v: f"{v:.4f}")
    print(f"| {q} | {f(ma)} ± {f(sa)} ({len(a)}) | {f(mb)} ± {f(sb)} ({len(b)}) | {mb - ma:+.4f} | {t:+.2f} |")

#!/usr/bin/env python3
"""A-024 shift test (orch 23:16Z): is poisson.mg_precision=mixed (FP32 V-cycles from the FP64 residual) shifted from FFT's eps, or is the
difference run-to-run (chaotic) spread? Copy of results/a012-spread-t2/spread.py with a mixed group.
Every run starts from the same scorecard restart and averages over the same window (o009-ours-60x76x90-v1's). The samples per solver
are the independent full-window runs (different rank counts, so different round-off, so different trajectories).
Usage (repo root): spread.py   -- reads the errors.json files listed below, prints per-quantity means, sample std, and Welch's t\nof the mixed group against fft (the adoption test: every |t| < 2), and against the FP64 2-cycle group."""
import json, math
from pathlib import Path
from statistics import mean, stdev

C = Path(".collab/coord/runs")
def ej(path, name):
    j = json.loads(Path(path).read_text())
    return j["runs"][name]

FFT = {
    "v1 (np 4, laptop, 397a509)": (C / "2026-12-12-aniruddh-o009-ours-60x76x90-v1/errors.json", "sim"),
    "job 310 (np 3, d1)": (C / "2026-12-12-aniruddh-a012-div-m60x76x90-lab-12900k/fft/errors.json/errors.json", "fft"),
    "job 302 (np 6, lab-2)": (C / "2026-12-12-aniruddh-a012-spread-m60x76x90/fft-np6/errors.json", "fft-np6"),
    "job 302 (np 2, lab-2)": (C / "2026-12-12-aniruddh-a012-spread-m60x76x90/fft-np2/errors.json", "fft-np2"),
}
T2 = {   # two V(2,1) cycles per solve (tol 1e-2: exactly 2.00 cycles in every solve), d1 job 314, build cc12fde
    "job 314 (np 5, d1)": (C / "2026-12-12-aniruddh-a012-spread-t2-m60x76x90/t2-np5/errors.json", "t2-np5"),
    "job 314 (np 2, d1)": (C / "2026-12-12-aniruddh-a012-spread-t2-m60x76x90/t2-np2/errors.json", "t2-np2"),
    "job 314 (np 1, d1)": (C / "2026-12-12-aniruddh-a012-spread-t2-m60x76x90/t2-np1/errors.json", "t2-np1"),
}
MIX = {   # mg_precision=mixed at the ADR-0009 operating point (2 fixed V(2,1) cycles), lab-4 job 164, main 228e534
    "job 164 (np 5, lab-4)": (C / "2026-12-13-aniruddh-a024-spread-mixed-lab-12900k-4/mix-np5/errors.json/errors.json", "mix-np5"),
    "job 164 (np 2, lab-4)": (C / "2026-12-13-aniruddh-a024-spread-mixed-lab-12900k-4/mix-np2/errors.json/errors.json", "mix-np2"),
    "job 164 (np 1, lab-4)": (C / "2026-12-13-aniruddh-a024-spread-mixed-lab-12900k-4/mix-np1/errors.json/errors.json", "mix-np1"),
}
MIX_EXTRA = {   # the first-look pair, lab-4 job 163 (5ed565b = b02603a's tree; mixed arithmetic as 228e534): a 4th mixed run, and a 4th FP64 run
    "mix": ("job 163 (np 3, lab-4)", C / "2026-12-12-aniruddh-a024-acc-pair-lab-12900k-4/mix/errors.json/errors.json", "mix"),
    "mg2": ("job 163 FP64 (np 3, lab-4)", C / "2026-12-12-aniruddh-a024-acc-pair-lab-12900k-4/dbl/errors.json/errors.json", "dbl"),
}
import os
LOCAL = os.environ.get("A024_LOCAL")   # before registration: read the local errors.json files
if LOCAL:
    MIX = {k: (Path(LOCAL) / n / "errors.json" / "errors.json", n) for k, (p, n) in MIX.items()}
Q = ["U+", "urms+", "vrms+", "wrms+", "uv+", "Re_tau"]
def load(runs):
    out = {}
    for k, (p, n) in runs.items():
        try:
            out[k] = ej(p, n)
        except (OSError, KeyError, json.JSONDecodeError) as e:
            print(f"skip {k}: {e}")
    return out
data = {"fft": load(FFT), "mg2": load(T2), "mix": load(MIX)}
ext = {g: (lab, p, n) for g, (lab, p, n) in MIX_EXTRA.items()}
data4 = {g: dict(data[g]) for g in data}
for g, (lab, p, n) in ext.items():
    try:
        data4[g][lab] = ej(p, n)
    except (OSError, KeyError, json.JSONDecodeError) as e:
        print(f"skip {lab}: {e}")
print("| run | " + " | ".join(Q) + " |")
print("|---|" + "---|" * len(Q))
for lab in data4:
    for k, r in data4[lab].items():
        print(f"| {lab}: {k} | " + " | ".join(f"{r[q]:.4f}" if q != "Re_tau" else f"{r[q]:.1f}" for q in Q) + " |")
def welch(A, B, ga, gb, title):
    print(f"\n**{title}**\n")
    print(f"| q | {ga} mean ± sd (n) | {gb} mean ± sd (n) | {gb} − {ga} | Welch t |")
    print("|---|---|---|---|---|")
    worst = 0.0
    for q in Q:
        a = [r[q] for r in A.values()]; b = [r[q] for r in B.values()]
        ma, mb, sa, sb = mean(a), mean(b), stdev(a), stdev(b)
        t = (mb - ma) / math.sqrt(sa ** 2 / len(a) + sb ** 2 / len(b)); worst = max(worst, abs(t))
        f = (lambda v: f"{v:.1f}") if q == "Re_tau" else (lambda v: f"{v:.4f}")
        print(f"| {q} | {f(ma)} ± {f(sa)} ({len(a)}) | {f(mb)} ± {f(sb)} ({len(b)}) | {mb - ma:+.4f} | {t:+.2f} |")
    print(f"\nlargest |t|: {worst:.2f} -> {'every |t| < 2: PASS' if worst < 2 else 'some |t| >= 2: FAIL'}")
welch(data["fft"], data["mix"], "fft", "mixed", "ADOPTION TEST: mixed (job 164, 3 runs) vs fft (4 spread runs)")
welch(data4["fft"], data4["mix"], "fft", "mixed", "with job 163's mixed run as a 4th sample")
welch(data4["mg2"], data4["mix"], "FP64 mg", "mixed", "mixed (4) vs FP64 multigrid at 2 cycles (jobs 314 + 163, 4 runs)")
welch(data4["fft"], data4["mg2"], "fft", "FP64 mg", "context: FP64 multigrid at 2 cycles (4) vs fft (4)")

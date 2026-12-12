"""A-016 at x16 (240x76x360) on lab-4: medians of 3 interleaved repeats (step, poisson_solve, momentum: ms/step, max over ranks)."""
import json, statistics as st
from pathlib import Path
D = Path(__file__).parent
def ms(r, k):
    t = json.load(open(r / "run.json"))["timers"]; return t[k]["max"] / t["step"]["calls"] * 1e3
out = ["| np | variant | grid | step ms/step | poisson_solve ms/step | momentum ms/step |", "|---|---|---|---|---|---|"]
med = {}
for np_ in (1, 4):
    for v in ("fft", "dbl", "mix"):
        runs = sorted(p for p in D.glob(f"n{np_}-{v}-r*") if p.is_dir())
        if not runs: continue
        g = json.load(open(runs[0] / "run.json"))["results"].get("process_grid", "")
        m = {k: [ms(r, k) for r in runs] for k in ("step", "poisson_solve", "momentum")}
        med[np_, v] = {k: st.median(x) for k, x in m.items()}
        out.append(f"| {np_} | {v} | {g} | " + " | ".join(f"{st.median(x):.1f} ({min(x):.1f}–{max(x):.1f})" for x in m.values()) + " |")
lines = ["", "Ratios:"]
for np_ in (1, 4):
    d, x = med[np_, "dbl"], med[np_, "mix"]
    lines.append(f"- np {np_}: mixed / double: solve {x['poisson_solve'] / d['poisson_solve']:.3f}, step {x['step'] / d['step']:.3f}")
    if (np_, "fft") in med:
        f = med[np_, "fft"]; lines.append(f"- np {np_}: F = MG / FFT solve: double {d['poisson_solve'] / f['poisson_solve']:.2f}, mixed {x['poisson_solve'] / f['poisson_solve']:.2f}; step MG / FFT: double {d['step'] / f['step']:.3f}, mixed {x['step'] / f['step']:.3f}")
for v in ("dbl", "mix"):
    lines.append(f"- solve np 1 -> np 4 speedup, {v}: {med[1, v]['poisson_solve'] / med[4, v]['poisson_solve']:.2f}x")
txt = "\n".join(out + lines); print(txt); (D / "tab.md").write_text(txt + "\n")

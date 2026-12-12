#!/usr/bin/env python3
"""A-017 cycle-shape scan: per shape, F = poisson_solve(mg) / poisson_solve(fft) of the same repeat (mean, min, max over repeats), ms/step,
cycles/solve, and from the shape's residual run the relative residual after its cycles, the per-cycle factor r^(1/cycles), max |div U|.
Usage: python3 -I results/a017/summ.py DIR (the job's output dir: fft-rN, SHAPE-rN, SHAPE-res)."""
import json, sys, statistics as st
from pathlib import Path

def load(d):
    j = json.load(open(d / "run.json"))
    m, t = j["results"], j["timers"]
    steps = m["steps"] - m.get("warmup_steps", 0)
    ps = t["poisson_solve"]; ps = ps["max"] if isinstance(ps, dict) else ps
    divs = []
    for l in open(d / "log.txt"):
        if "INFO ]" in l:
            p = l.split("INFO ]")[1].split()
            if len(p) >= 9 and p[0].isdigit():
                try: divs.append(float(p[7]))
                except ValueError: pass
    return dict(solve=ps / (steps * m.get("projections_per_step", 3)), step=m["time_per_step_s"], cyc=m.get("mg_cycles_per_solve", 0),
                res=m.get("mg_last_residual", 0), div=max(divs) if divs else float("nan"))

D = Path(sys.argv[1]); runs = {d.name: load(d) for d in D.iterdir() if (d / "run.json").exists()}
reps = sorted({n.split("-r")[1] for n in runs if n.startswith("fft-r")})
shapes = sorted({n.rsplit("-", 1)[0] for n in runs if not n.startswith("fft")}, key=lambda s: (s[-1], s))
print(f"FFT: {st.mean(runs[f'fft-r{r}']['step'] for r in reps)*1e3:.2f} ms/step, solve {st.mean(runs[f'fft-r{r}']['solve'] for r in reps)*1e3:.3f} ms "
      f"(repeats {len(reps)})")
print("| shape | cycles/solve | F mean | F min–max | ms/step | residual after its cycles | factor per cycle | max div (timing runs) |")
print("|---|---|---|---|---|---|---|---|")
for s in shapes:
    F = [runs[f"{s}-r{r}"]["solve"] / runs[f"fft-r{r}"]["solve"] for r in reps if f"{s}-r{r}" in runs]
    ms = [runs[f"{s}-r{r}"]["step"] * 1e3 for r in reps if f"{s}-r{r}" in runs]
    dv = max(runs[f"{s}-r{r}"]["div"] for r in reps if f"{s}-r{r}" in runs)
    cyc = runs[f"{s}-r{reps[0]}"]["cyc"]
    rr = runs.get(f"{s}-res", {})
    res = rr.get("res", float("nan")); fac = res ** (1 / rr["cyc"]) if rr and rr.get("cyc") else float("nan")
    print(f"| {s} | {cyc:.2f} | {st.mean(F):.3f} | {min(F):.3f}–{max(F):.3f} | {st.mean(ms):.2f} | {res:.2e} | {fac:.3f} | {dv:.2e} |")

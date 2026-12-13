#!/usr/bin/env python3
"""v7 input: F(n) = multigrid / FFT poisson_solve per step at n cells per rank, FP64 ('dbl') and mixed ('mix'), from d1 job 326
(results/o017proj-v7/v7fn/: stock np 1/5, x4 np 1/4, x16 np 1/4, fft/dbl/mix x 3, main 228e534). Medians of 3, max over ranks.
Writes fn.json and fn.md. Run from the repo root."""
import json, statistics as st
from pathlib import Path
D = Path("results/o017proj-v7/v7fn")
CELLS = {"s": 60 * 76 * 90, "x4": 120 * 76 * 180, "x16": 240 * 76 * 360}
def ms(r, k):
    t = json.load(open(r / "run.json"))["timers"]; return t[k]["max"] / t["step"]["calls"] * 1e3
rows, out = [], []
for sz, np_ in (("s", 1), ("s", 5), ("x4", 1), ("x4", 4), ("x16", 1), ("x16", 4)):
    m, g = {}, {}
    for v in ("fft", "dbl", "mix"):
        runs = sorted(p for p in D.glob(f"{sz}-n{np_}-{v}-r*") if p.is_dir())
        m[v] = {k: st.median([ms(r, k) for r in runs]) for k in ("poisson_solve", "step")}
        m[v]["spread"] = (max(ms(r, "poisson_solve") for r in runs) - min(ms(r, "poisson_solve") for r in runs)) / m[v]["poisson_solve"]
        g[v] = json.load(open(runs[0] / "run.json"))["results"].get("process_grid", "")
    n = CELLS[sz] / np_
    rec = {"size": sz, "np": np_, "n": n, "grid_fft": g["fft"], "grid_mg": g["dbl"],
           "F_dbl": m["dbl"]["poisson_solve"] / m["fft"]["poisson_solve"], "F_mix": m["mix"]["poisson_solve"] / m["fft"]["poisson_solve"],
           "solve_ms": {v: m[v]["poisson_solve"] for v in m}, "step_ms": {v: m[v]["step"] for v in m},
           "spread": {v: m[v]["spread"] for v in m}}
    out.append(rec)
    rows.append(f"| {sz} | {np_} | {n:,.0f} | {g['fft']} / {g['dbl']} | {m['fft']['poisson_solve']:.1f} | {m['dbl']['poisson_solve']:.1f} | "
                f"{m['mix']['poisson_solve']:.1f} | **{rec['F_dbl']:.2f}** | **{rec['F_mix']:.2f}** | "
                f"{m['dbl']['step'] / m['fft']['step']:.3f} / {m['mix']['step'] / m['fft']['step']:.3f} | "
                f"{max(rec['spread'].values()) * 100:.1f} % |")
hdr = ("| mesh | np | cells per rank | grid fft / mg | solve fft | solve FP64 | solve mixed | $F$ FP64 | $F$ mixed | step mg/fft FP64 / mixed | "
       "largest solve spread |\n|---|---|---|---|---|---|---|---|---|---|---|")
txt = "Medians of 3 interleaved repeats, `poisson_solve` in ms/step (max over ranks); d1, main 228e534.\n\n" + hdr + "\n" + "\n".join(rows)
print(txt); Path("results/o017proj-v7/fn.md").write_text(txt + "\n"); json.dump(out, open("results/o017proj-v7/fn.json", "w"), indent=1)

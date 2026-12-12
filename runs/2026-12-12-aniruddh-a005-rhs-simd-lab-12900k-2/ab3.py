"""A-005 A/B/C: medians of the phase timers (ms per step, max over ranks) from results/a005/a005ab/<case>-<variant>-r<k>/run.json.
A = main's channel.cpp (build-a023b), B = A-005 (rhs per row, omp simd), C = B + -fno-math-errno. Writes ab.md next to this script."""
import json, statistics as st, sys
from pathlib import Path
D = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "a005ab")
CASES = [("s1", "stock 60x76x90, np 1"), ("s5", "stock 60x76x90, np 5 (1x1x5)"), ("x4", "x4 120x76x180, np 1")]
PH = ["step", "momentum", "sgs", "poisson"]
def ms(run, k):
    t = json.load(open(run / "run.json"))["timers"]
    return t[k]["max"] / t["step"]["calls"] * 1e3
rows, out = {}, []
for c, label in CASES:
    for v in "ABEF":
        runs = sorted(p for p in D.glob(f"{c}-{v}-r*") if p.is_dir())
        rows[c, v] = {k: [ms(r, k) for r in runs] for k in PH}
out.append("| case | variant | n | " + " | ".join(f"{k} ms/step" for k in PH) + " | momentum vs A | step vs A |")
out.append("|---|---|---|" + "---|" * (len(PH) + 2))
for c, label in CASES:
    a = {k: st.median(rows[c, "A"][k]) for k in PH}
    for v in "ABEF":
        r = rows[c, v]; m = {k: st.median(r[k]) for k in PH}
        cells = " | ".join(f"{m[k]:.2f} ({min(r[k]):.2f}–{max(r[k]):.2f})" for k in PH)
        out.append(f"| {label} | {v} | {len(r['step'])} | {cells} | {m['momentum'] / a['momentum'] - 1:+.1%} | {m['step'] / a['step'] - 1:+.1%} |")
txt = "\n".join(out)
print(txt)
(Path(__file__).parent / "ab3.md").write_text("Medians (min–max) of 3 interleaved repeats; max over ranks.\n\n" + txt + "\n")

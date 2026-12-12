"""A-021: A (A-020 build, generic transfers) vs B (vectorisable transfers), same job, interleaved; F = poisson_solve / FFT's at the same np
(timer max over ranks per timed step); kernel shares of B with timers (rank 0)."""
import json, glob, statistics, sys
root = sys.argv[1] if len(sys.argv) > 1 else "results/a021"
def runs(tag):
    out = []
    for f in sorted(glob.glob(f"{root}/{tag}-r*/run.json")):
        j = json.load(open(f)); t = j["timers"]["poisson_solve"]; m = j["results"]
        out.append((t["max"] / t["calls"] * 1e3, m["time_per_step_s"] * 1e3, m))
    return out
med = statistics.median
print("| np | grid | FFT solve ms/step | A solve | B solve | B/A | F A | F B | step FFT / A / B ms |")
print("|---|---|---|---|---|---|---|---|---|")
for n in (1, 5):
    f, a, b = runs(f"n{n}-fft"), runs(f"n{n}-A"), runs(f"n{n}-B")
    sf, sa, sb = med([x[0] for x in f]), med([x[0] for x in a]), med([x[0] for x in b])
    print(f"| {n} | {b[0][2]['process_grid']} | {sf:.2f} | {sa:.2f} ({min(x[0] for x in a):.2f}–{max(x[0] for x in a):.2f}) | {sb:.2f} ({min(x[0] for x in b):.2f}–{max(x[0] for x in b):.2f}) | {sb/sa:.3f} | {sa/sf:.2f} | {sb/sf:.2f} | "
          f"{med([x[1] for x in f]):.1f} / {med([x[1] for x in a]):.1f} / {med([x[1] for x in b]):.1f} |")
K = ["smooth", "residual", "restrict", "prolong", "ghosts", "coarse", "other"]
print()
print("| B with timers | solve ms/step | " + " | ".join(K) + " |")
print("|---|---|" + "---|" * len(K))
for tag in ("n1-Bt", "n5-Bt", "n4-Bt"):
    R = runs(tag)
    if not R: continue
    sh = [med([r[2][f"mg_k_{k}_s"] / r[2]["mg_solve_s"] for r in R]) * 100 for k in K]
    print(f"| {tag} ({R[0][2]['process_grid']}) | {med([r[0] for r in R]):.2f} | " + " | ".join(f"{s:.1f} %" for s in sh) + " |")
for t in ("n5-A-res", "n5-B-res"):
    m = json.load(open(f"{root}/{t}/run.json"))["results"]
    print(f"\n{t}: relative residual after 2 cycles (last solve) {m['mg_last_residual']:.10e}, cycles/solve {m['mg_cycles_per_solve']}", end="")
print()

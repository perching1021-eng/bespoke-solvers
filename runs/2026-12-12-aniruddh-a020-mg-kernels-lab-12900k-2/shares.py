"""A-020: per-kernel split of the multigrid solve (run.json results.mg_k_*), medians over repeats; F = poisson_solve(mg) / poisson_solve(fft)
at the same np (timer 'poisson_solve' max over ranks, per timed step)."""
import json, glob, statistics, sys, os
root = sys.argv[1] if len(sys.argv) > 1 else "results/a020"
K = ["smooth", "residual", "restrict", "prolong", "ghosts", "coarse", "other"]
def load(tag):
    out = []
    for d in sorted(glob.glob(f"{root}/{tag}-r*/run.json")):
        j = json.load(open(d)); m = j["results"]; t = j["timers"]["poisson_solve"]
        out.append((m, t["max"] / t["calls"] * 1e3, m["time_per_step_s"] * 1e3))
    return out
med = lambda xs: statistics.median(xs)
print("| config | grid | ms/step | solve ms/step (max over ranks) | F | timer overhead | " + " | ".join(K) + " | MPI (comm) |")
print("|---|---|---|---|---|---|" + "---|" * (len(K) + 1))
for tag, ref, off in (("n1-mgt", "n1-fft", None), ("n5-mgt", "n5-fft", "n5-mg"), ("n5-mxt", "n5-fft", None), ("n4-mgt", "n4-fft", None), ("x4n4-mgt", None, None)):
    R = load(tag)
    if not R: continue
    sol = med([r[1] for r in R]); step = med([r[2] for r in R])
    F = sol / med([r[1] for r in load(ref)]) if ref else float("nan")
    ov = (sol / med([r[1] for r in load(off)]) - 1) * 100 if off else float("nan")
    tot = med([r[0]["mg_solve_s"] for r in R])
    sh = [med([r[0][f"mg_k_{k}_s"] / r[0]["mg_solve_s"] for r in R]) * 100 for k in K]
    cm = med([r[0]["mg_comm_s"] / r[0]["mg_solve_s"] for r in R]) * 100
    g = R[0][0]["process_grid"]
    print(f"| {tag} | {g} | {step:.1f} | {sol:.2f} | {F:.2f} | {ov:+.1f} % | " + " | ".join(f"{s:.1f} %" for s in sh) + f" | {cm:.1f} % |")
print()
print("max over ranks / rank 0, per kernel (load imbalance and waiting):")
for tag in ("n5-mgt", "n4-mgt", "x4n4-mgt"):
    R = load(tag)
    print(f"  {tag}: " + ", ".join(f"{k} {med([r[0][f'mg_k_{k}_max_s'] / max(r[0][f'mg_k_{k}_s'], 1e-12) for r in R]):.2f}" for k in K))

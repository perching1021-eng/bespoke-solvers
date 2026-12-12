"""A-023: A (A-021 build = main's solver tree) vs B (ghost exchange: both neighbours at once, no exchange before the first smoothing of a
zero-filled level), same job, interleaved; F = poisson_solve / FFT's at the same np (timer max over ranks per timed step); B with timers:
kernel shares and the per-level ghost split (rank 0; max over ranks)."""
import json, glob, statistics, sys
root = sys.argv[1] if len(sys.argv) > 1 else "results/a023"
def runs(tag):
    out = []
    for f in sorted(glob.glob(f"{root}/{tag}-r*/run.json")):
        j = json.load(open(f)); t = j["timers"]["poisson_solve"]; m = j["results"]
        out.append((t["max"] / t["calls"] * 1e3, m["time_per_step_s"] * 1e3, m))
    return out
med = statistics.median
rng = lambda v: f"{min(v):.2f}–{max(v):.2f}"
print("| np | grid (mg) | FFT solve ms/step | A solve | B solve | B/A | F A | F B | step FFT / A / B ms |")
print("|---|---|---|---|---|---|---|---|---|")
for n in (1, 4, 5, 8):
    f, a, b = runs(f"n{n}-fft"), runs(f"n{n}-A"), runs(f"n{n}-B")
    if not (f and a and b): continue
    sf, sa, sb = med([x[0] for x in f]), med([x[0] for x in a]), med([x[0] for x in b])
    print(f"| {n} | {b[0][2]['process_grid']} | {sf:.2f} | {sa:.2f} ({rng([x[0] for x in a])}) | {sb:.2f} ({rng([x[0] for x in b])}) | "
          f"{sb/sa:.3f} | {sa/sf:.2f} | {sb/sf:.2f} | {med([x[1] for x in f]):.1f} / {med([x[1] for x in a]):.1f} / {med([x[1] for x in b]):.1f} |")
K = ["smooth", "residual", "restrict", "prolong", "ghosts", "coarse", "other"]
print()
print("| B with timers | solve ms/step | " + " | ".join(K) + " | MPI (comm) |")
print("|---|---|" + "---|" * (len(K) + 1))
for tag in ("n5-Bt", "n4-Bt", "n8-Bt"):
    R = runs(tag)
    if not R: continue
    sh = [med([r[2][f"mg_k_{k}_s"] / r[2]["mg_solve_s"] for r in R]) * 100 for k in K]
    cm = med([r[2]["mg_comm_s"] / r[2]["mg_solve_s"] for r in R]) * 100
    print(f"| {tag} ({R[0][2]['process_grid']}) | {med([r[0] for r in R]):.2f} | " + " | ".join(f"{s:.1f} %" for s in sh) + f" | {cm:.1f} % |")
print()
print("Ghost exchange per level, B with timers (first repeat; rank 0; us per call = time / calls; share = of the ghosts kernel):")
for tag in ("n5-Bt", "n4-Bt", "n8-Bt"):
    R = runs(tag)
    if not R: continue
    m = R[0][2]; tot = m["mg_k_ghosts_s"]; l = 0; parts = []
    while f"mg_g{l}_calls" in m:
        c = m[f"mg_g{l}_calls"]
        if c:
            parts.append(f"L{l} {int(m[f'mg_g{l}_cells'])} cells/{int(m[f'mg_g{l}_ranks'])} ranks: {int(c)} calls, "
                         f"{1e6 * m[f'mg_g{l}_s'] / c:.1f} us/call, MPI {100 * m[f'mg_g{l}_mpi_s'] / max(m[f'mg_g{l}_s'], 1e-30):.0f} %, "
                         f"{100 * m[f'mg_g{l}_s'] / tot:.0f} % of ghosts (max/r0 {m[f'mg_g{l}_max_s'] / max(m[f'mg_g{l}_s'], 1e-30):.2f})")
        l += 1
    print(f"  {tag} ({m['process_grid']}):"); [print("    " + p) for p in parts]
for t in ("n5-A-res", "n5-B-res", "n4-A-res", "n4-B-res"):
    try: m = json.load(open(f"{root}/{t}/run.json"))["results"]
    except FileNotFoundError: continue
    print(f"{t}: relative residual after 2 cycles (last solve) {m['mg_last_residual']:.10e}, cycles/solve {m['mg_cycles_per_solve']}")

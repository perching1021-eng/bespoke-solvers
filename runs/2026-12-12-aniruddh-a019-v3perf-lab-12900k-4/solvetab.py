"""Per series and rank count: process grid, median ms/step, median poisson_solve ms/step, mg comm ms/step (from run.json)."""
import json, glob, os, statistics, sys
root = sys.argv[1]
print("| series | np | grid | agglomerations | ms/step | poisson_solve ms/step | mg_comm ms/step | repeats |")
print("|---|---|---|---|---|---|---|---|")
for s in ("stock", "x4", "x16"):
    for np_ in (1, 2, 4):
        runs = sorted(glob.glob(f"{root}/ours-{s}/runs/np{np_}-t1-r*/run.json"))
        if not runs: continue
        step, solve, comm, grid, lev = [], [], [], None, None
        for f in runs:
            d = json.load(open(f)); r = d["results"]; t = d["timers"]; n = r["steps"]
            ts = t["poisson_solve"]; k = ts["calls"]  # timed steps (after warm-up); mean over ranks
            step.append(r["time_per_step_s"] * 1e3); solve.append(ts["mean"] / k * 1e3); comm.append(r.get("mg_comm_s", 0) / k * 1e3)
            grid = r.get("process_grid"); lev = r.get("poisson_mg_levels", "").count("ranks]")
        print(f"| {s} | {np_} | {grid} | {lev} | {statistics.median(step):.1f} | {statistics.median(solve):.1f} | {statistics.median(comm):.1f} | {len(runs)} |")

#!/usr/bin/env python3
"""Turn a strong-scaling results directory into per-step timings and speedups.

Usage:  python3 bench/parse_logs.py results/strong-<case>-<stamp> [--warmup 10] [--drop-last 1]

Reads log.n<N>.r<rep> files written by run_strong.sh (any OpenFOAM solver log works).
Per run it extracts, for the steps after the warm-up and before the last --drop-last
steps (setup_case.sh writes the fields on the final step, and that write would otherwise
be timed as if it were compute):
  * time per step from the cumulative 'ExecutionTime' (CPU s, 2 decimals) and
    'ClockTime' (wall s, whole seconds) lines. Both are reported because they can
    disagree: if CPU << wall, ranks were waiting without spinning (oversubscription,
    I/O, sleep-based MPI progress).
  * linear-solver iterations per step, per field (p, Ux, ...), summed over correctors.
Writes summary.csv and summary.md into the results directory; plots if matplotlib exists.
"""
import argparse
import csv
import glob
import os
import re
import statistics as st
from collections import defaultdict

RE_TIME = re.compile(r"^Time = ([-+0-9.eE]+)s?\s*$")
RE_EXEC = re.compile(r"ExecutionTime = ([-+0-9.eE]+) s\s+ClockTime = ([-+0-9.eE]+) s")
RE_SOLVE = re.compile(r"^(\w+):\s+Solving for (\w+), Initial residual = [-+0-9.eE]+, "
                      r"Final residual = [-+0-9.eE]+, No Iterations (\d+)")
RE_LOG = re.compile(r"log\.n(\d+)\.r(\d+)$")


def parse_log(path):
    """Return list of steps: dict(time, exec, clock, iters{field: n})."""
    steps, cur = [], None
    with open(path, errors="replace") as f:
        for line in f:
            line = line.rstrip("\n")
            m = RE_TIME.match(line)
            if m:
                cur = {"time": float(m.group(1)), "exec": None, "clock": None,
                       "iters": defaultdict(int), "solver": {}}
                steps.append(cur)
                continue
            if cur is None:
                continue
            m = RE_SOLVE.match(line)
            if m:
                cur["iters"][m.group(2)] += int(m.group(3))
                cur["solver"][m.group(2)] = m.group(1)
                continue
            m = RE_EXEC.search(line)
            if m:
                cur["exec"], cur["clock"] = float(m.group(1)), float(m.group(2))
    return [s for s in steps if s["exec"] is not None]


def per_step(steps, warmup, drop_last=0):
    if drop_last > 0:
        steps = steps[:-drop_last]
    if len(steps) <= warmup + 2:
        raise ValueError(f"only {len(steps)} complete steps; need more than warmup+2")
    a, b = steps[warmup], steps[-1]
    n = len(steps) - 1 - warmup
    exec_dt = [steps[i]["exec"] - steps[i - 1]["exec"] for i in range(warmup + 1, len(steps))]
    fields = sorted({k for s in steps[warmup + 1:] for k in s["iters"]})
    iters = {k: st.mean(s["iters"].get(k, 0) for s in steps[warmup + 1:]) for k in fields}
    solvers = {k: next(s["solver"][k] for s in steps if k in s["solver"]) for k in fields}
    return {
        "steps_measured": n,
        "cpu_per_step": (b["exec"] - a["exec"]) / n,
        "cpu_per_step_median": st.median(exec_dt),
        "wall_per_step": (b["clock"] - a["clock"]) / n,   # 1 s resolution over n steps
        "iters": iters, "solvers": solvers,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("resdir")
    ap.add_argument("--warmup", type=int, default=10)
    ap.add_argument("--drop-last", type=int, default=1,
                    help="steps to ignore at the end (the final step writes fields)")
    args = ap.parse_args()

    runs = defaultdict(list)
    for path in sorted(glob.glob(os.path.join(args.resdir, "log.n*.r*"))):
        m = RE_LOG.search(path)
        if not m:
            continue
        try:
            r = per_step(parse_log(path), args.warmup, args.drop_last)
        except ValueError as e:
            print(f"skip {os.path.basename(path)}: {e}")
            continue
        wall_file = path + ".wall"
        r["total_wall"] = float(open(wall_file).read()) if os.path.exists(wall_file) else float("nan")
        runs[int(m.group(1))].append(r)
    if not runs:
        raise SystemExit("no usable logs found")

    ns = sorted(runs)
    best = {n: min(runs[n], key=lambda r: r["cpu_per_step"]) for n in ns}
    t1 = best[ns[0]]["cpu_per_step"] * ns[0]          # serial-equivalent reference
    fields = sorted({k for n in ns for k in best[n]["iters"]})
    pfield = "p" if "p" in fields else ("p_rgh" if "p_rgh" in fields else None)

    rows = []
    for n in ns:
        b = best[n]
        t = b["cpu_per_step"]
        spread = (max(r["cpu_per_step"] for r in runs[n]) / t - 1) * 100 if len(runs[n]) > 1 else 0.0
        rows.append({
            "ranks": n, "repeats": len(runs[n]),
            "t_step_cpu_s": round(t, 5), "t_step_cpu_median_s": round(b["cpu_per_step_median"], 5),
            "t_step_wall_s": round(b["wall_per_step"], 5),
            "repeat_spread_pct": round(spread, 1),
            "speedup": round(t1 / t, 3), "efficiency": round(t1 / t / n, 3),
            "p_iters_per_step": round(b["iters"].get(pfield, float("nan")), 1) if pfield else "",
            "total_wall_s": round(b["total_wall"], 1),
        })

    with open(os.path.join(args.resdir, "summary.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)

    solver_txt = ", ".join(f"{k}: {best[ns[0]]['solvers'][k]}" for k in fields if k in best[ns[0]]["solvers"])
    md = [f"# Strong scaling: {os.path.basename(os.path.normpath(args.resdir))}", "",
          f"Warm-up steps skipped: {args.warmup}. Final steps dropped: {args.drop_last} (field write). "
          f"Best of repeats shown. Linear solvers: {solver_txt}.", "",
          "| ranks | t/step CPU (s) | t/step CPU median (s) | t/step wall (s) | speedup | efficiency | p iters/step | repeat spread |",
          "|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        md.append(f"| {r['ranks']} | {r['t_step_cpu_s']} | {r['t_step_cpu_median_s']} | {r['t_step_wall_s']} | {r['speedup']} | "
                  f"{r['efficiency']} | {r['p_iters_per_step']} | {r['repeat_spread_pct']}% |")
    md += ["", "Wall time per step has 1 s resolution over the measured window; trust CPU time "
           "unless the two disagree by more than ~10%, which signals waiting (see notes/04). "
           "If mean and median CPU time differ by more than a few %, some steps were unusually "
           "slow (I/O, another program, throttling): look at the log before trusting the mean."]
    open(os.path.join(args.resdir, "summary.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    x = [r["ranks"] for r in rows]
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.2))
    axs[0].plot(x, [r["speedup"] for r in rows], marker="o", color="#257de0", lw=1.5, label="measured")
    axs[0].plot(x, x, ls="--", color="#666666", lw=1, label="ideal")
    axs[0].set_xlabel("MPI ranks"); axs[0].set_ylabel("speedup $T_1/T_N$"); axs[0].legend(frameon=False)
    axs[1].plot(x, [r["efficiency"] for r in rows], marker="o", color="#257de0", lw=1.5)
    axs[1].axhline(1, ls="--", color="#666666", lw=1)
    axs[1].set_xlabel("MPI ranks"); axs[1].set_ylabel("parallel efficiency $S/N$"); axs[1].set_ylim(0, 1.1)
    for ax in axs:
        ax.grid(True, color="#e6e6e6", lw=0.6); ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(args.resdir, "scaling.png"), dpi=150)
    print("plot:", os.path.join(args.resdir, "scaling.png"))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Scaling / benchmark harness: runs a command over rank counts with repeats and writes a run record.

  python3 bench/run_scaling.py --cmd "mpirun -np {np} --bind-to core build/ch395 --mode triad --out {out}" \
      --np 1,2,4 --repeats 5 --machine aniruddh-laptop --slug triad-p-cores --record

Placeholders in --cmd: {np} ranks, {threads} OpenMP threads per rank (also exported as OMP_NUM_THREADS),
{out} a fresh output directory per run. Parsers: runjson (our solver's run.json in {out}),
openfoam (ExecutionTime per step from the log on stdout), wall (external wall clock only).
--pre-repeat CMD runs before EVERY repeat, untimed (same placeholders); its stdout and stderr go to {out}/clocks.txt. A non-zero exit
is logged there and the repeat runs anyway. With --dry-run the hook still runs (its output is printed) and the timed command does not,
so a hook can be checked without timing anything. Example: perf_channel395.sh COOL_EACH=1 (a cool-down before each repeat).
Schema of record.json: docs/performance-methodology.md section 6. Stdlib only; matplotlib optional.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shlex
import socket
import statistics
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sh(cmd, cwd=ROOT):
    p = subprocess.run(cmd, cwd=cwd, shell=True, text=True, capture_output=True)
    return p.stdout.strip() if p.returncode == 0 else ""


def host_info():
    cpu = "?"
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                cpu = line.split(":", 1)[1].strip()
                break
    except OSError:
        cpu = platform.processor() or "?"
    return {"hostname": socket.gethostname(), "cpu": cpu, "logical_cpus": os.cpu_count(),
            "os": f"{platform.system()} {platform.release()}"}


def parse_runjson(out_dir: Path, stdout: str, warmup: int):
    p = out_dir / "run.json"
    if not p.exists():
        raise RuntimeError(f"no run.json in {out_dir}")
    j = json.loads(p.read_text())
    res = j.get("results", {})
    return {"wall_s": j.get("wall_s"), "steps": res.get("steps"),
            "time_per_step_s": res.get("time_per_step_s"), "dt": res.get("dt"), "cells": res.get("cells"),
            "timers": {k: v.get("mean") for k, v in j.get("timers", {}).items()},
            "timers_max": {k: v.get("max") for k, v in j.get("timers", {}).items()},
            "git_binary": j.get("git")}


TIME_RE = re.compile(r"^Time = (\S+)", re.M)
DT_RE = re.compile(r"^deltaT = ([0-9.eE+-]+)", re.M)
# fixed-step pimpleFoam prints no "deltaT =" lines; run_baseline.sh states the controlDict deltaT in its header line
DT_HDR_RE = re.compile(r"^# run_baseline: .*\bdeltaT=([0-9.eE+-]+)", re.M)
CELLS_HDR_RE = re.compile(r"^# run_baseline: .*\bcells=(\d+)", re.M)
HYG_HDR_RE = re.compile(r"^# run_baseline: .*\bhygiene=([01])", re.M)   # OpenFOAM timing hygiene (run_baseline.sh); absent before it
EXEC_RE = re.compile(r"^ExecutionTime = ([0-9.eE+-]+) s", re.M)


def parse_openfoam(out_dir: Path, stdout: str, warmup: int):
    steps = TIME_RE.findall(stdout)
    ex = [float(x) for x in EXEC_RE.findall(stdout)]
    if not ex:
        raise RuntimeError("no 'ExecutionTime = ... s' lines in output (is the solver log on stdout?)")
    tps = None
    if len(ex) > warmup + 1:
        tps = (ex[-1] - ex[warmup]) / (len(ex) - 1 - warmup)
    dts = [float(x) for x in DT_RE.findall(stdout)] or [float(x) for x in DT_HDR_RE.findall(stdout)]
    cells = CELLS_HDR_RE.search(stdout)
    hyg = HYG_HDR_RE.search(stdout)
    return {"wall_s": ex[-1], "steps": len(steps), "time_per_step_s": tps, "timers": {},
            "dt": statistics.median(dts) if dts else None, "cells": int(cells.group(1)) if cells else None,
            "of_hygiene": int(hyg.group(1)) if hyg else None,
            "note": "wall_s = OpenFOAM ExecutionTime (CPU time of rank 0, solver only)"}


def parse_wall(out_dir, stdout, warmup):
    return {}


MPICOUNT_LIB = ROOT / "bench" / "mpicount" / "libmpicount.so"


def read_mpicount(run_out: Path, steps):
    """Compact per-rank (mean) MPI profile by category, also per step when steps are known."""
    p = run_out / "mpicount.json"
    if not p.exists():
        return None
    j = json.loads(p.read_text())
    cats = {}
    for name, f in j.get("functions", {}).items():
        c = cats.setdefault(f["category"], {"calls": 0.0, "bytes": 0.0, "time_s": 0.0})
        c["calls"] += f["calls"]["mean"]
        c["bytes"] += f["bytes"]["mean"]
        c["time_s"] += f["time_s"]["mean"]
    out = {"ranks": j.get("ranks"), "injected": j.get("injected"), "totals_per_rank": j.get("totals_per_rank"),
           "by_category": cats, "functions": j.get("functions")}
    if steps:
        out["per_step"] = {k: {kk: v / steps for kk, v in c.items()} for k, c in cats.items()}
        out["per_step"]["mpi_time_s"] = j["totals_per_rank"]["mpi_time_s"]["mean"] / steps
        out["per_step"]["injected_s"] = j["totals_per_rank"]["injected_delay_s"]["mean"] / steps
    return out


PARSERS = {"runjson": parse_runjson, "openfoam": parse_openfoam, "wall": parse_wall}


def ints(s):
    return [int(x) for x in str(s).split(",") if x.strip()]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cmd", required=True)
    ap.add_argument("--np", default="1")
    ap.add_argument("--threads", default="1")
    ap.add_argument("--repeats", type=int, default=5)
    ap.add_argument("--warmup", type=int, default=5, help="steps excluded (openfoam parser)")
    ap.add_argument("--parser", choices=list(PARSERS), default="runjson")
    ap.add_argument("--machine", default="unknown", help="stem of bench/machines/<machine>.md")
    ap.add_argument("--slug", required=True)
    ap.add_argument("--question", default="")
    ap.add_argument("--outdir", help="default: results/bench/<UTC date>-<slug>")
    ap.add_argument("--record", action="store_true", help="push the record to coord via collab.py run add")
    ap.add_argument("--timeout", type=float, default=3600)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--pre-repeat", default="", help="shell command run before every repeat, untimed; output to {out}/clocks.txt")
    ap.add_argument("--cells", type=float, help="problem size in cells (if the solver does not report it)")
    ap.add_argument("--mpicount", action="store_true",
                    help="LD_PRELOAD bench/mpicount/libmpicount.so: per-step MPI calls/bytes/time in the record")
    ap.add_argument("--inject-us", type=float, default=0.0, help="with --mpicount: injected latency alpha (us)")
    ap.add_argument("--inject-ns-per-byte", type=float, default=0.0, help="with --mpicount: injected beta (ns/B)")
    a = ap.parse_args()

    if (a.inject_us or a.inject_ns_per_byte) and not a.mpicount:
        ap.error("--inject-* needs --mpicount")
    if a.mpicount and not MPICOUNT_LIB.exists():
        ap.error(f"{MPICOUNT_LIB} not built: run `make -C bench/mpicount`")
    now = datetime.now(timezone.utc).replace(microsecond=0)
    outdir = Path(a.outdir) if a.outdir else ROOT / "results" / "bench" / f"{now:%Y%m%dT%H%M%SZ}-{a.slug}"
    if not (ROOT / "bench" / "machines" / f"{a.machine}.md").exists():
        print(f"warning: bench/machines/{a.machine}.md does not exist (create it from TEMPLATE.md)", file=sys.stderr)
    git = {"describe": sh("git describe --always --dirty --abbrev=10"),
           "branch": sh("git rev-parse --abbrev-ref HEAD")}
    git["dirty"] = git["describe"].endswith("-dirty")
    if git["dirty"]:
        print("warning: working tree is dirty -- the record will say so; commit first for clean provenance", file=sys.stderr)

    points = []
    for np_ in ints(a.np):
        for th in ints(a.threads):
            pt = {"np": np_, "threads": th, "runs": []}
            for r in range(a.repeats):
                run_out = outdir / "runs" / f"np{np_}-t{th}-r{r}"
                cmd = a.cmd.format(np=np_, threads=th, out=str(run_out))
                pre = None
                if a.pre_repeat:
                    pre = subprocess.run(a.pre_repeat.format(np=np_, threads=th, out=str(run_out)), shell=True, cwd=ROOT,
                                         text=True, capture_output=True, timeout=a.timeout)
                    pre_txt = pre.stdout + pre.stderr + (f"pre-repeat rc={pre.returncode}\n" if pre.returncode else "")
                if a.dry_run:
                    if pre is not None:
                        print(pre_txt, end="")
                    print(cmd)
                    continue
                run_out.mkdir(parents=True, exist_ok=True)
                if pre is not None:
                    (run_out / "clocks.txt").write_text(pre_txt)
                env = dict(os.environ, OMP_NUM_THREADS=str(th))
                if a.mpicount:
                    # absolute: the command may cd elsewhere first (run_baseline.sh runs pimpleFoam inside its case directory)
                    env.update(LD_PRELOAD=str(MPICOUNT_LIB), MPICOUNT_DIR=str(run_out.resolve()),
                               MPICOUNT_DELAY_US=str(a.inject_us), MPICOUNT_DELAY_NS_PER_BYTE=str(a.inject_ns_per_byte))
                t0 = time.perf_counter()
                p = subprocess.run(cmd, shell=True, cwd=ROOT, env=env, text=True,
                                   capture_output=True, timeout=a.timeout)
                ext = time.perf_counter() - t0
                (run_out / "stdout.txt").write_text(p.stdout)
                (run_out / "stderr.txt").write_text(p.stderr)
                if p.returncode != 0:
                    print(f"FAILED (rc={p.returncode}): {cmd}\n{p.stderr[-2000:]}", file=sys.stderr)
                    sys.exit(1)
                res = PARSERS[a.parser](run_out, p.stdout, a.warmup)
                res["external_wall_s"] = ext
                if a.cells and not res.get("cells"):
                    res["cells"] = a.cells
                if a.mpicount:
                    res["mpi"] = read_mpicount(run_out, res.get("steps"))
                if res.get("wall_s") is None:
                    res["wall_s"] = ext
                pt["runs"].append(res)
                tps = res.get("time_per_step_s")
                print(f"np={np_:<3} t={th:<2} rep={r}  wall={res['wall_s']:.4f}s"
                      + (f"  per-step={tps:.6f}s" if tps else ""))
            if a.dry_run:
                continue
            walls = [x["wall_s"] for x in pt["runs"]]
            pt["median_wall_s"] = statistics.median(walls)
            pt["min_wall_s"] = min(walls)
            pt["spread_pct"] = 100 * (max(walls) - min(walls)) / pt["median_wall_s"] if pt["median_wall_s"] else None
            tpss = [x["time_per_step_s"] for x in pt["runs"] if x.get("time_per_step_s")]
            pt["median_time_per_step_s"] = statistics.median(tpss) if tpss else None
            med = sorted(pt["runs"], key=lambda x: x["wall_s"])[len(pt["runs"]) // 2]
            pt["median_run"] = {k: med.get(k) for k in ("time_per_step_s", "steps", "dt", "cells", "mpi", "of_hygiene")}
            points.append(pt)
    if a.dry_run:
        return 0

    derived = {"strong_speedup": {}, "strong_efficiency": {}, "basis": ""}
    for th in ints(a.threads):
        pts = sorted([p for p in points if p["threads"] == th], key=lambda p: p["np"])
        key = "median_time_per_step_s" if all(p["median_time_per_step_s"] for p in pts) else "median_wall_s"
        derived["basis"] = key
        base = pts[0]
        for p in pts:
            s = base[key] / p[key]
            derived["strong_speedup"][f"{p['np']}x{th}"] = round(s, 4)
            derived["strong_efficiency"][f"{p['np']}x{th}"] = round(s * base["np"] / p["np"], 4)

    rec = {"schema": 1, "slug": a.slug, "question": a.question, "created_utc": now.isoformat().replace("+00:00", "Z"),
           "agent": (ROOT / ".agent").read_text().strip() if (ROOT / ".agent").exists() else "?",
           "machine": a.machine, "git": git, "host": host_info(), "command": a.cmd, "parser": a.parser,
           "env": {k: os.environ[k] for k in ["OMP_PLACES", "OMP_PROC_BIND", "MPIRUN_FLAGS", "OF_TIMING_HYGIENE"] if k in os.environ},
           "warmup_steps": a.warmup, "cells": a.cells,
           "mpicount": {"enabled": a.mpicount, "inject_us": a.inject_us, "inject_ns_per_byte": a.inject_ns_per_byte},
           "points": points, "derived": derived}
    recdir = outdir / "record"
    recdir.mkdir(parents=True, exist_ok=True)
    (recdir / "record.json").write_text(json.dumps(rec, indent=2))
    notes = ROOT / "docs" / "templates" / "run-notes.md"
    (recdir / "notes.md").write_text((notes.read_text() if notes.exists() else "# Run\n").replace("<slug>", a.slug)
                                     .replace("**Question:** one sentence.", f"**Question:** {a.question or 'TODO'}"))
    print(f"\nrecord: {recdir}/record.json")
    print(f"{'point':<8} {'median':>12} {'spread%':>8} {'speedup':>8} {'eff':>6}   (basis: {derived['basis']})")
    for p in points:
        k = f"{p['np']}x{p['threads']}"
        v = p["median_time_per_step_s"] or p["median_wall_s"]
        print(f"{k:<8} {v:>12.6f} {p['spread_pct']:>8.1f} {derived['strong_speedup'][k]:>8.3f} {derived['strong_efficiency'][k]:>6.2f}")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(5, 4))
        for th in ints(a.threads):
            pts = sorted([p for p in points if p["threads"] == th], key=lambda p: p["np"])
            ax.plot([p["np"] for p in pts], [derived["strong_speedup"][f"{p['np']}x{th}"] for p in pts], "o-", label=f"{th} thr/rank")
        nps = ints(a.np)
        ax.plot(nps, [n / nps[0] for n in nps], "k--", lw=1, label="ideal")
        ax.set_xlabel("MPI ranks"); ax.set_ylabel("speedup"); ax.set_title(a.slug); ax.legend()
        fig.tight_layout(); fig.savefig(recdir / "scaling.png", dpi=120)
    except ImportError:
        pass
    if a.record:
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "collab.py"), "run", "add", str(recdir), "--slug", a.slug],
                           text=True, capture_output=True)
        print((r.stdout + r.stderr).strip())
        print("Now fill in notes.md (question/result/conclusion) and re-run `collab.py run add` with the same slug.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

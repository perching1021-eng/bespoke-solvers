#!/usr/bin/env python3
"""A-036 v7: checks on a stock timing series, applied the SAME way whether it passes or fails the 5 % spread rule (Aniruddh 2026-12-13:
double-check before declaring the result). It changes no verdict: the gate is bench/score.py's, unchanged (ADR-0007).
For each np: per-repeat wall_s (the spread rule's input), external wall, time per step, steps, cells, process grid, MG span, finish time;
the spread recomputed from wall_s and from time_per_step; the thermal.log sample nearest each repeat (package C, P-MHz, throttle count).
Usage: check_retime.py <perf dir> [thermal.log] [--ref <perf dir of another series of the same size, e.g. r0 or lab-4>]"""
import json, statistics, sys
from datetime import datetime, timezone
from pathlib import Path

args = sys.argv[1:]
ref = None
if "--ref" in args:
    i = args.index("--ref"); ref = Path(args[i + 1]); del args[i:i + 2]
perf = Path(args[0]); therm = Path(args[1]) if len(args) > 1 else None

def ts(s):
    return datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)

samples = []
if therm and therm.exists():
    for l in therm.read_text().splitlines():
        f = l.split()
        if l.startswith("#") or len(f) < 12: continue
        samples.append((ts(f[0]), float(f[2]), f[9], int(f[11])))

def near(t):
    return min(samples, key=lambda s: abs((s[0] - t).total_seconds())) if samples else None

def series(p):
    out = {}
    for rj in sorted((p / "ours-stock" / "runs").glob("np*-t1-r*/run.json")):
        n = int(rj.parent.name.split("-")[0][2:]); d = json.loads(rj.read_text()); r = d["results"]
        out.setdefault(n, []).append((rj.parent.name, d, r))
    return out

def rec_runs(p):
    rec = json.loads((p / "ours-stock" / "record" / "record.json").read_text())
    return {pt["np"]: pt for pt in rec["points"]}

def spread(v):
    return 100 * (max(v) - min(v)) / statistics.median(v)

for name, p in (("SERIES", perf), ("REF", ref)):
    if not p: continue
    print(f"== {name}: {p}")
    rr, ss = rec_runs(p), series(p)
    for n in sorted(ss):
        pt = rr.get(n, {})
        walls = [x["wall_s"] for x in pt.get("runs", [])]
        tps = [x["time_per_step_s"] for x in pt.get("runs", [])]
        ext = [x.get("external_wall_s") for x in pt.get("runs", [])]
        print(f"  np{n}: harness spread {pt.get('spread_pct', float('nan')):.2f} % | recomputed from wall_s {spread(walls):.2f} % | "
              f"from time/step {spread(tps):.2f} % | from external wall {spread(ext):.2f} % | median time/step {statistics.median(tps)*1e3:.3f} ms")
        for (rn, d, r), w, e in zip(ss[n], walls, ext):
            s = near(ts(d["finished_utc"])) if d.get("finished_utc") else None
            print(f"    {rn}: wall {w:.3f} s ext {e:.3f} s  {r['time_per_step_s']*1e3:.3f} ms/step  steps {r['steps']} cells {r['cells']} "
                  f"grid {r['process_grid']} span {r.get('mg_span_ratio')}  done {d.get('finished_utc', '?')[11:19]}"
                  + (f"  | pkg {s[1]:.0f} C P {s[2]} MHz throttle {s[3]}" if s else ""))
        same = {(r["steps"], r["cells"], r["process_grid"], r.get("poisson_mg_precision"), d["git"]) for _, d, r in ss[n]}
        print(f"    recipe identical across repeats: {len(same) == 1} {same if len(same) > 1 else ''}")
if samples:
    print(f"thermal: {len(samples)} samples, pkg max {max(s[1] for s in samples):.0f} C, throttle count {samples[0][3]} -> {samples[-1][3]} "
          f"(+{samples[-1][3] - samples[0][3]})")

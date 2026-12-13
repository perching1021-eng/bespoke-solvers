#!/usr/bin/env python3
"""A-046 step 1: roofline of `momentum` (rhs + RK update) from existing timing records; no new runs. Usage: roofline.py <coord runs dir>"""
import json, statistics, sys
from pathlib import Path
RUNS = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".collab/coord/runs")
B = 184  # compulsory DRAM bytes per cell per stage (upper bound; see notes.md)
SETS = [("v7, key off", "2026-12-13-aniruddh-a036-v7perf-lab-12900k-4", 40), ("v8 candidate, key on", "2026-12-13-aniruddh-v8d1-timing-lab-12900k-4", 60)]
print(f"| run | size | np | momentum ms/step | share | core-ns per cell-stage | implied GB/s at {B} B |\n|---|---|---|---|---|---|---|")
for lab, rec, nx in SETS:
    P = [p for p in (RUNS / rec).glob("perf-*") if p.is_dir()][0]
    for s, mult in (("stock", 1), ("x4", 4), ("x16", 16)):
        for n in (1, 2, 4):
            fs = sorted(P.glob(f"ours-{s}/runs/np{n}-t1-r*/run.json"))
            if not fs: continue
            v = []
            for f in fs:
                j = json.loads(f.read_text()); t = j["timers"]; tps = j["results"]["time_per_step_s"]
                v.append((tps * t["momentum"]["mean"] / t["step"]["mean"], t["momentum"]["mean"] / t["step"]["mean"]))
            m = statistics.median(x[0] for x in v); sh = statistics.median(x[1] for x in v)
            cells = mult * nx * 50 * 48; ns = m / (cells * 3) * 1e9
            print(f"| {lab} | {s} | {n} | {m*1e3:.2f} | {sh:.3f} | {ns*n:.2f} | {B/ns:.1f} |")

#!/usr/bin/env python3
"""Cost split per write window and field drift between snapshots of a run_split.sh case (O-021). Standard library only.
Usage: split_report.py CASE [CASE ...]"""
import re, sys
from pathlib import Path

PH = ["chemistry", "species", "energy", "momentum", "pressure"]   # species includes chemistry in the raw timers; subtracted below


def times(case):
    t = [d for d in case.iterdir() if re.fullmatch(r"[0-9.e+-]+", d.name) and (d / "uniform").is_dir()]
    return sorted(t, key=lambda d: float(d.name))


def profile(f):
    out = {}
    for b in re.findall(r"\{([^{}]*)\}", f.read_text()):
        d = re.search(r'description\s+"?([^";]+)"?;', b)
        t, c = re.search(r"totalTime\s+([^;]+);", b), re.search(r"calls\s+([^;]+);", b)
        if d and t:
            k = d.group(1).strip()
            a = out.setdefault(k, [0.0, 0])
            a[0] += float(t.group(1)); a[1] += int(c.group(1)) if c else 0
    return out


def field(f):
    s = f.read_text(); m = re.search(r"internalField\s+nonuniform List<(scalar|vector)>\s*\d+\s*\((.*?)\n\)", s, re.S)
    if not m:
        return None
    return [float(x) for x in re.findall(r"[-+0-9.eE]+", m.group(2))]


for case in map(Path, sys.argv[1:]):
    ts = times(case); log = (case / "log.reactingFoam").read_text()
    print(f"\n## {case.name}\nfinished: {'yes' if log.rstrip().endswith('End') else 'NO'}; steps {len(re.findall(r'^Time = ', log, re.M))}")
    ex = re.findall(r"ExecutionTime = ([0-9.]+) s", log)
    print(f"ExecutionTime {ex[-1] if ex else '?'} s")
    prev = {}
    print("| window end [s] | steps | s/step | " + " | ".join(f"{p} %" for p in PH) + " | other % |\n|" + "---|" * (len(PH) + 4))
    for d in ts:
        f = d / "uniform" / "profiling"
        if not f.is_file():
            continue
        cur = profile(f); g = lambda k, i: cur.get(k, [0, 0])[i] - prev.get(k, [0, 0])[i]
        main = max(cur, key=lambda k: cur[k][0]); tot = g(main, 0); n = g("phase::momentum", 1)
        if n and tot > 0:
            v = {p: g("phase::" + p, 0) for p in PH}; v["species"] -= v["chemistry"]
            print(f"| {d.name} | {n} | {tot/n:.4g} | " + " | ".join(f"{100*v[p]/tot:.1f}" for p in PH) + f" | {100*(1-sum(v.values())/tot):.1f} |")
        prev = cur
    print("\nDrift between consecutive snapshots: rms change / field range at the end")
    names = [n for n in ("T", "U", "CH4", "O2", "CO2", "H2O", "CO", "OH", "NO") if (ts[-1] / n).is_file()]
    print("| from | to | " + " | ".join(names) + " |\n|" + "---|" * (len(names) + 2))
    data = [{n: field(d / n) for n in names} for d in ts]
    for a, b, x, y in zip(ts, ts[1:], data, data[1:]):
        row = []
        for n in names:
            e = data[-1][n]; r = max(e) - min(e) if e else 0
            row.append(f"{(sum((p-q)**2 for p, q in zip(x[n], y[n]))/len(y[n]))**.5/r:.2e}" if x[n] and y[n] and r else "n/a")
        print(f"| {a.name} | {b.name} | " + " | ".join(row) + " |")

#!/usr/bin/env python3
"""Phase A verdict (v9 attempt 2; prereg results/v9a2/prereg-phaseA.md, decision rule orch 07:09 UTC 14 Dec, unchanged).
Per arm: the 10 repeats' time per step (record.json), each repeat's sampler summary (samples.txt: mean MHz, max package C,
AnonHugePages, stack address, THP flag) and start state (clocks.txt). clean = spread <= 2.5 % AND no split, where a split is a gap
between consecutive sorted repeats > 2.5 % of the median with >= 2 repeats on each side (my operational definition, in the prereg).
Decision (AMENDED by orch 07:30:50 UTC 14 Dec, msg 20261214T073050Z, before anyone had read an A2/A3 result; script changed 07:37 UTC,
after I had read A2/A3/P2): layout: A2 clean -> A2 (ASLR off) is the fix; A2 not clean -> STOP. A3 is only a replicate of A1 (never a fix):
A1 and A3 are pooled to 20 repeats and reported. power (unchanged): P3 clean -> P3; else P2 clean -> P2; else STOP.
Clean needs both spreads <= 2.5 % (time per step, and the record's wall spread_pct that score.py gates on); any disagreement is printed.
Original rule, superseded: layout: A1 clean -> none; else A3 clean -> A3; else A2 clean -> A2; else STOP. Usage: python3 results/v9a2/analyse_phaseA.py [root] (default results/v9a2/fetched) > verdict.txt"""
import json, re, statistics, sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "results/v9a2/fetched")
LIM = 2.5


def arm(d: Path):
    rec = next(d.glob("ours-*/record/record.json"))
    p = json.loads(rec.read_text())["points"][0]
    runs = []
    for i, r in enumerate(p["runs"]):
        rd = rec.parent.parent / "runs" / f"np{p['np']}-t1-r{i}"
        summ = (rd / "samples.txt").read_text().strip().splitlines()[-1] if (rd / "samples.txt").exists() else ""
        m = dict(re.findall(r"(mean_MHz|max_pkgC|max_AnonHugePages_kB|stack|THP_enabled) (\S+)", summ))
        clk = (rd / "clocks.txt").read_text() if (rd / "clocks.txt").exists() else ""
        c0 = re.search(r"repeat-start .* pkg_C (\d+)", clk)
        runs.append({"ms": r["time_per_step_s"] * 1e3, "MHz": float(m.get("mean_MHz", "nan")), "pkgmax": m.get("max_pkgC"),
                     "ahp": m.get("max_AnonHugePages_kB"), "stack": m.get("stack"), "thp": m.get("THP_enabled"),
                     "pkg0": c0.group(1) if c0 else "-"})
    t = [r["ms"] for r in runs]
    med = statistics.median(t)
    spread = 100 * (max(t) - min(t)) / med
    s = sorted(t)
    split = any((s[k + 1] - s[k]) / med * 100 > LIM for k in range(1, len(s) - 2))   # >= 2 on each side
    gaps = [round((s[k + 1] - s[k]) / med * 100, 2) for k in range(len(s) - 1)]
    mhz = [r["MHz"] for r in runs]
    corr = statistics.correlation(t, mhz) if len(set(mhz)) > 1 and all(x == x for x in mhz) else float("nan")
    wsp = p["spread_pct"]   # the gate's spread (score.py reads the record's spread_pct: whole-run wall times)
    return {"runs": runs, "median": med, "spread": spread, "wspread": wsp, "split": split, "gaps": gaps, "corr": corr,
            "clean": spread <= LIM and wsp <= LIM and not split, "defs_agree": (spread <= LIM) == (wsp <= LIM)}


def main():
    res = {}
    for d in sorted(ROOT.glob("*/perf-*-v9a2*")):
        name = d.name.split("-v9a2")[-1]
        try:
            res[name] = a = arm(d)
        except (StopIteration, FileNotFoundError):
            print(f"== {name}: no record.json yet (arm incomplete), skipped")
            continue
        print(f"== {name} ({d.parent.name}/{d.name}): median {a['median']:.4f} ms, spread {a['spread']:.2f} % (time/step; record's wall spread_pct {a['wspread']:.2f} %"
              f"{'' if a['defs_agree'] else ', DEFINITIONS DISAGREE'}), split {a['split']}, "
              f"CLEAN {a['clean']}; corr(time, MHz) {a['corr']:+.2f}; sorted gaps % {a['gaps']}")
        for i, r in enumerate(a["runs"]):
            print(f"   r{i} {r['ms']:9.4f} ms  MHz {r['MHz']:6.0f}  pkg start {r['pkg0']:>3} max {r['pkgmax']}  AHP {r['ahp']}  "
                  f"THP {r['thp']}  stack {r['stack']}")
    c = lambda k: k in res and res[k]["clean"]
    layout = "A2 (ASLR off)" if c("A2") else "STOP"
    power = "P3" if c("P3") else "P2" if c("P2") else "STOP"
    if "A1" in res and "A3" in res:
        pool = [r["ms"] for k in ("A1", "A3") for r in res[k]["runs"]]
        med = statistics.median(pool)
        out = [round(x, 4) for x in pool if (x - med) / med * 100 > LIM]
        print(f"\nA1+A3 pooled (replicates, ASLR on): n {len(pool)}, median {med:.4f} ms, spread {100 * (max(pool) - min(pool)) / med:.2f} %, "
              f"repeats > {LIM} % above the median: {len(out)} {out}")
    print(f"\nDECISION (pre-registered rule as amended by orch 07:30 UTC): layout fix = {layout}; power fix = {power}; "
          f"{'Phase B may be pre-registered' if 'STOP' not in (layout, power) else 'STOP: v9 stays NOT CLAIMABLE as registered'}")
    missing = [k for k in ("A1", "A2", "A3", "P1", "P2", "P3") if k not in res]
    if missing:
        print(f"MISSING arms: {missing}")


main()

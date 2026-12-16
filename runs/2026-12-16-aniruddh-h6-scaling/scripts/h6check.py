#!/usr/bin/env python3
"""A-068 host6: per-point verdicts under the pre-registered rules (prereg 08:16 UTC, addendum 1 08:24 UTC, addendum 2 09:42 UTC,
addendum 3 11:04 UTC (orch: siblings limit 0.10 + 0.02 np, decided before any step time was read), 15 Dec).

Usage: h6check.py SERIES_DIR...   each SERIES_DIR is a harness series outdir (perf-<M>-m<MESH>-<V>/ours-<size> or of-<size>),
                                  holding record/record.json and runs/np<N>-t1-r<k>/samples.txt (SAMPLE=1)
       [--json FILE]              also write the verdicts as JSON

A repeat is unclean if
  (a) co-tenant: its cotenant line has siblings > 0.10 + 0.02 np busy CPUs (addendum 3: the kernel's own sibling load grows about
                 0.013-0.015 per rank on a quiet package), or pkg_rest > 3.0 busy CPUs (addendum 2: every layout of this plan uses
                 package 1, where the service alone reads 1.4-2.5; other_pkg is recorded, not judged);
  (b) throttle:  its throttle line shows a rise > 0 on a package that hosts its ranks (the cotenant line's 'packages');
  (c) clock:     its mean_MHz is more than 3 % below the median mean_MHz of the point's repeats;
  (d) other-on-own (addendum 2): its cotenant line's other_on_own (the fraction of samples with >= 1 runnable thread of another
                 user on the run's own CPUs) is > 0.05;
  (e) sampler:   its cotenant WARNING line says the sampler sat on an own or sibling CPU;
  or its samples.txt lacks any of those lines (no-data).
A point needs a re-time if any repeat is unclean or its spread is > 5 %. The cap (at most 2 re-times per point, all causes
together; the last one stands) is applied by the job, not here.
"""
import json
import re
import statistics
import sys
from pathlib import Path

SIB_BASE, SIB_PER_RANK, REST_MAX, CLOCK_DROP, SPREAD_MAX, OO_MAX = 0.10, 0.02, 3.0, 0.03, 5.0, 0.05
RE_SUM = re.compile(r"^summary: samples (\d+) mean_MHz (\d+)")
RE_COT = re.compile(r"^cotenant: busy_cpus own ([\d.]+) siblings ([\d.]+) pkg_rest ([\d.]+) other_pkg ([\d.]+) "
                    r"other_on_own (\S+) \(own cpus ([\d,]+); packages ([\d,]+);")
RE_THR = re.compile(r"^throttle: package_throttle_count before (\S+) after (\S+) rise (\S+) ")


def repeat_facts(samples: Path) -> dict:
    f = {"file": str(samples)}
    if not samples.exists():
        return f
    for line in samples.read_text(errors="replace").splitlines():
        if m := RE_SUM.match(line):
            f["samples"], f["mean_MHz"] = int(m[1]), int(m[2])
        elif m := RE_COT.match(line):
            f.update(own=float(m[1]), siblings=float(m[2]), pkg_rest=float(m[3]), other_pkg=float(m[4]),
                     other_on_own=None if m[5] == "na" else float(m[5]), own_cpus=m[6], packages=[int(x) for x in m[7].split(",")])
        elif line.startswith("cotenant: WARNING sampler"):
            f["sampler_clash"] = line.strip()
        elif m := RE_THR.match(line):
            f["rise"] = [None if x == "na" else int(x) for x in m[3].split(",")]
    return f


def check_series(sd: Path) -> list:
    rec = json.loads((sd / "record" / "record.json").read_text())
    code = "ours" if sd.name.startswith("ours-") else "openfoam"
    size = sd.name.split("-", 1)[1]
    out = []
    for p in rec["points"]:
        n, reps = p["np"], []
        for k in range(len(p["runs"])):
            reps.append(repeat_facts(sd / "runs" / f"np{n}-t{p['threads']}-r{k}" / "samples.txt"))
        mhz = [r["mean_MHz"] for r in reps if r.get("mean_MHz")]
        ref = statistics.median(mhz) if mhz else None
        bad = []
        for k, r in enumerate(reps):
            why = []
            if not all(x in r for x in ("mean_MHz", "siblings", "rise")) or not r.get("samples") or r.get("other_on_own") is None:
                why.append("no-data")
            else:
                if r["siblings"] > SIB_BASE + SIB_PER_RANK * n or r["pkg_rest"] > REST_MAX:
                    why.append(f"co-tenant (siblings {r['siblings']:.2f}, rest {r['pkg_rest']:.2f})")
                rise = [r["rise"][i] for i in r["packages"] if i < len(r["rise"])]
                if any(x is None for x in rise) or any(x > 0 for x in rise if x is not None):
                    why.append(f"throttle (rise {r['rise']} on packages {r['packages']})")
                if ref and r["mean_MHz"] < (1 - CLOCK_DROP) * ref:
                    why.append(f"clock ({r['mean_MHz']} MHz < 97 % of median {ref:.0f})")
                if r["other_on_own"] > OO_MAX:
                    why.append(f"other-on-own ({r['other_on_own']:.2f} of samples)")
            if r.get("sampler_clash"):
                why.append("sampler (on an own or sibling cpu)")
            if why:
                bad.append({"repeat": k, "why": why})
        sp = p.get("spread_pct") or 0.0
        reasons = sorted({w.split(" ")[0] for b in bad for w in b["why"]}) + (["spread"] if sp > SPREAD_MAX else [])
        out.append({"code": code, "size": size, "np": n, "series": str(sd), "median_time_per_step_s": p.get("median_time_per_step_s"),
                    "spread_pct": round(sp, 2), "median_MHz": ref, "unclean_repeats": bad, "reasons": reasons,
                    "verdict": "RETIME" if reasons else "CLEAN", "repeats": reps})
    return out


def main(argv):
    js = None
    if "--json" in argv:
        i = argv.index("--json"); js = argv[i + 1]; argv = argv[:i] + argv[i + 2:]
    allv = []
    for d in argv:
        allv += check_series(Path(d))
    for v in allv:
        t = v["median_time_per_step_s"]
        print(f"{v['code']:8s} {v['size']:5s} np{v['np']:<3d} {v['verdict']:6s} median {t * 1e3 if t else float('nan'):9.3f} ms "
              f"spread {v['spread_pct']:5.2f} % MHz {v['median_MHz'] or 'na'}  {', '.join(v['reasons']) or '-'}"
              + "".join(f"\n    r{b['repeat']}: {'; '.join(b['why'])}" for b in v["unclean_repeats"]))
    if js:
        Path(js).write_text(json.dumps(allv, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

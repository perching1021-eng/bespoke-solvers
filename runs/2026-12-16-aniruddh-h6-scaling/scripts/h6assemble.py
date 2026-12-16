#!/usr/bin/env python3
"""A-068 host6: build each series' final record from the main pass and its point re-times (prereg addendum 1: at most 2 re-times
per point, all causes together; the LAST one stands, clean or not; nothing is dropped).

Usage: h6assemble.py FINAL_OUT MAIN_OUT [RT_OUT...]
  MAIN_OUT, RT_OUT: harness outdirs (perf-<M>-m<MESH>-<V>), each with <series>/record/{record.json,state.txt,bindings.txt};
  RT_OUTs in the order they ran. A re-time series holds only the re-timed np (the job runs it with NPS=<np>).
  FINAL_OUT/<series>/record/ gets:
  - record.json: the main record with each re-timed point replaced by its latest re-time. Every point says where it came from
    ('h6_source'). 'h6_assembled' lists the inputs and keeps every superseded point whole, with its runs. 'derived' is recomputed with
    run_scaling.py's formula.
  - state.txt: the main series' lines, then each re-time's lines, with the series tag renamed <series>.<rt dir name>. That way
    score.py's thermal_notes reports every series' start and end, re-times included, instead of letting one overwrite the other.
  - bindings.txt and notes.md: main's, then each re-time's bindings appended.
"""
import copy
import json
import shutil
import sys
from pathlib import Path


def derived(points):
    d = {"strong_speedup": {}, "strong_efficiency": {}, "basis": ""}
    for th in sorted({p["threads"] for p in points}):
        pts = sorted([p for p in points if p["threads"] == th], key=lambda p: p["np"])
        key = "median_time_per_step_s" if all(p["median_time_per_step_s"] for p in pts) else "median_wall_s"
        d["basis"], base = key, pts[0]
        for p in pts:
            s = base[key] / p[key]
            d["strong_speedup"][f"{p['np']}x{th}"] = round(s, 4)
            d["strong_efficiency"][f"{p['np']}x{th}"] = round(s * base["np"] / p["np"], 4)
    return d


def main(final, main_out, rts):
    final, main_out, rts = Path(final), Path(main_out), [Path(x) for x in rts]
    for sd in sorted(p for p in main_out.iterdir() if (p / "record" / "record.json").exists()):
        name = sd.name
        rec = json.loads((sd / "record" / "record.json").read_text())
        for p in rec["points"]:
            p["h6_source"] = "main"
        info = {"main": str(sd), "retimes": [], "superseded": []}
        state = (sd / "record" / "state.txt").read_text() if (sd / "record" / "state.txt").exists() else ""
        binds = (sd / "record" / "bindings.txt").read_text() if (sd / "record" / "bindings.txt").exists() else ""
        for rt in rts:
            rd = rt / name / "record"
            if not (rd / "record.json").exists():
                continue
            r = json.loads((rd / "record.json").read_text())
            info["retimes"].append({"series": str(rt / name), "np": [q["np"] for q in r["points"]], "command": r["command"],
                                    "git": r.get("git"), "created_utc": r.get("created_utc")})
            for q in r["points"]:
                i = next(j for j, p in enumerate(rec["points"]) if (p["np"], p["threads"]) == (q["np"], q["threads"]))
                info["superseded"].append(copy.deepcopy(rec["points"][i]))
                q = copy.deepcopy(q)
                q["h6_source"] = f"retime {rt.name}"
                rec["points"][i] = q
            if (rd / "state.txt").exists():
                for line in (rd / "state.txt").read_text().splitlines():
                    w = line.split(" ", 2)
                    if w[0] == "state" and len(w) >= 2 and w[1].startswith(name + "-"):
                        line = " ".join([w[0], w[1].replace(name, f"{name}.{rt.name}", 1)] + w[2:])
                    state += line + "\n"
            if (rd / "bindings.txt").exists():
                binds += f"== re-time {rt.name}\n" + (rd / "bindings.txt").read_text()
        rec["derived"] = derived(rec["points"])
        rec["h6_assembled"] = info
        od = final / name / "record"
        od.mkdir(parents=True, exist_ok=True)
        (od / "record.json").write_text(json.dumps(rec, indent=2))
        (od / "state.txt").write_text(state)
        (od / "bindings.txt").write_text(binds)
        if (sd / "record" / "notes.md").exists():
            shutil.copy(sd / "record" / "notes.md", od / "notes.md")
        src = [p["h6_source"] for p in rec["points"]]
        print(f"{name}: {len(rec['points'])} points, sources {src}, {len(info['superseded'])} superseded")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2], sys.argv[3:]))

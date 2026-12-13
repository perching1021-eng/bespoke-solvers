"""O-017 v8: latency exposure from interleaved base/inj20 pairs (jobs 170 lab-4, 329 d1). Usage: expo_analyse.py <outdir> [...]
exposure = (median t_inj - median t_base) / injected per step (bench/model/project.latency_exposure's definition, on medians over rounds);
per-round exposures give the spread. Writes <outdir>/exposure.json."""
import json, statistics as st, sys
from pathlib import Path
def rec(p):
    r = json.load(open(p / "record" / "record.json")); pt = max(r["points"], key=lambda q: q["np"])
    ps = pt["median_run"]["mpi"]["per_step"]
    return {"t": pt["median_time_per_step_s"], "inj": ps.get("injected_s", 0.0), "p2p": ps["p2p_send"]["calls"],
            "coll": ps["collective"]["calls"], "a2a": ps.get("alltoall", {}).get("calls", 0),
            "runs": [x["time_per_step_s"] for x in pt.get("runs", [])] if pt.get("runs") and isinstance(pt["runs"][0], dict) else None}
for d in map(Path, sys.argv[1:]):
    out = {}
    cfgs = sorted({p.name.split("-")[0] for p in d.iterdir() if p.is_dir() and (p / "record").exists()})
    for c in cfgs:
        rounds = sorted({int(p.name.rsplit("-r", 1)[1]) for p in d.glob(f"{c}-base-r*")})
        if not rounds: continue
        B = [rec(d / f"{c}-base-r{k}") for k in rounds]; I = [rec(d / f"{c}-inj-r{k}") for k in rounds if (d / f"{c}-inj-r{k}").exists()]
        tb = st.median(x["t"] for x in B); ti = st.median(x["t"] for x in I); inj = st.median(x["inj"] for x in I)
        per = [(i["t"] - b["t"]) / i["inj"] for b, i in zip(B, I)]
        out[c] = {"rounds": len(I), "t_base_ms": 1e3 * tb, "t_inj_ms": 1e3 * ti, "injected_ms": 1e3 * inj, "extra_ms": 1e3 * (ti - tb),
                  "exposure": (ti - tb) / inj, "exposure_rounds": per, "exposure_min": min(per), "exposure_max": max(per),
                  "base_spread_pct": 100 * (max(x["t"] for x in B) - min(x["t"] for x in B)) / tb,
                  "msgs_per_step": {"p2p_send": B[0]["p2p"], "collective": B[0]["coll"], "alltoall": B[0]["a2a"]}}
    if (d / "fftv2-seq-base").exists():
        b, i = rec(d / "fftv2-seq-base"), rec(d / "fftv2-seq-inj")
        out["fftv2-seq"] = {"t_base_ms": 1e3 * b["t"], "t_inj_ms": 1e3 * i["t"], "injected_ms": 1e3 * i["inj"], "extra_ms": 1e3 * (i["t"] - b["t"]),
                            "exposure": (i["t"] - b["t"]) / i["inj"], "note": "job 140's order: base x3 (median), then inj x3"}
    (d / "exposure.json").write_text(json.dumps(out, indent=1))
    print(f"== {d}")
    for c, v in out.items():
        rr = f" rounds {v['exposure_min']:.2f}..{v['exposure_max']:.2f} (n={v['rounds']}), base spread {v['base_spread_pct']:.1f} %, msgs {v['msgs_per_step']}" if "rounds" in v else f" ({v['note']})"
        print(f"  {c:9s} base {v['t_base_ms']:8.2f} ms  inj {v['t_inj_ms']:8.2f} ms  injected {v['injected_ms']:6.2f} ms/step  exposure {v['exposure']:.3f}{rr}")

#!/usr/bin/env python3
"""Scouting slice: the model's multigrid + momentum communication per rank per step against mpicount on the v9 calibration blocks
(o017-v9-calib-lab-12900k-2, lab-2 job 354: np 4 on 2x1x2, the v7 binary and keys, mg mixed, 2 fixed V(2,1) cycles per solve).
Model side = geometry.step's terms at the same N and grid (pinned model, results/wt-model 20bd4ce) with v9's settings."""
import contextlib, io, json, math, sys, copy
from pathlib import Path
rec = Path(sys.argv[1]); cal_dir = Path(sys.argv[2])
src = (rec / "v9proj.py").read_text().replace('OUT = Path("results/a037/v9")', 'OUT = Path("results/scout-comm/v9-out")')
ns = {"__name__": "v9"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(src, "v9proj", "exec"), ns)
geometry, BOX, MGM = ns["geometry"], ns["BOX"], ns["MGM"]
cal = ns["CAL"]["strong"][0]
g0, _ = ns["m"]["variant"](); g = copy.deepcopy(g0); g["box_cells"] = list(BOX)
PTS = {"b8": (16, 16), "b16": (32, 32), "b32": (64, 64), "b48": (96, 96), "b64": (128, 128), "b96": (192, 192), "x22": (160, 192)}
print("block    | measured p2p sends/step, MB/step, collectives/step | model: msgs mom+mg = tot, MB mom+mg = tot | ratio model/measured msgs, bytes")
rows = {}
for name, (nx, nz) in PTS.items():
    r = json.loads((cal_dir / f"{name}-long-r1" / "record" / "record.json").read_text())["points"][0]["median_run"]
    ps = r["mpi"]["per_step"]; m_msgs, m_bytes, m_coll = ps["p2p_send"]["calls"], ps["p2p_send"]["bytes"], ps["collective"]["calls"]
    N = (nx, BOX[1], nz); P = (2, 1, 2); n = nx * BOX[1] * nz / 4
    hb, _, hm, _ = geometry.halo(N, P, g["halo"], cal)
    face, _, nbr, selfdir = geometry.faces(N, P)
    fb = sum(face[d] for d in "xyz" if not selfdir[d]); nn = sum(nbr[d] for d in "xyz" if not selfdir[d])
    cyc = 3 * MGM["cycles_per_solve"]; levels = math.ceil(math.log2(max(n, 2.0)) / 3) + math.ceil(math.log2(4) / 3)
    mg_msgs = cyc * MGM["halo_planes"] * nn * levels; mg_bytes = cyc * MGM["halo_planes"] * 8.0 * fb * 4.0 / 3.0
    rows[name] = {"measured": {"msgs": m_msgs, "bytes": m_bytes, "coll": m_coll},
                  "model": {"msgs_mom": hm, "msgs_mg": mg_msgs, "bytes_mom": hb, "bytes_mg": mg_bytes, "levels": levels, "nn": nn, "fb": fb}}
    print(f"{name:8s} | {m_msgs:8.1f} {m_bytes/1e6:8.3f} {m_coll:6.1f} | {hm:5.0f}+{mg_msgs:5.0f} = {hm+mg_msgs:6.0f}, "
          f"{hb/1e6:6.3f}+{mg_bytes/1e6:6.3f} = {(hb+mg_bytes)/1e6:6.3f} | {(hm+mg_msgs)/m_msgs:5.2f} {(hb+mg_bytes)/m_bytes:5.2f}")
json.dump(rows, open("results/scout-comm/audit.json", "w"), indent=1)

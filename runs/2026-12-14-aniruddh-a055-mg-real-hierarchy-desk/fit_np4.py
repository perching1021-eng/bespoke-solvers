#!/usr/bin/env python3
"""A-055 (desk): fit ours' MG halo messages and bytes per (cycle x level x neighbour) on the solver's real hierarchy (hier_np4.py)
against mpicount at np 4 (v10 base calibration, results/v10/out/proj.md 'base: main d5b3e50': measured p2p minus the non-MG plan)."""
import io, contextlib, statistics, sys
sys.path.insert(0, "results/a055")
with contextlib.redirect_stdout(io.StringIO()):
    from hier_np4 import hierarchy
NY = 50; CYC = 6.0
PTS = {"b8": (16, 16), "b12": (24, 24), "b16": (32, 32), "b32": (64, 64), "b36": (72, 72), "b48": (96, 96), "b64": (128, 128),
       "b96": (192, 192), "x22": (160, 192)}
def struct(Nx, Nz):
    H = hierarchy(Nx, Nz, 2, 2, 4.0 / 40, 2.0 / 48)
    msgs = faces = 0
    for kind, NxG, NzG, px, pz, nx, nz in H[:-1]:
        if kind == "agg": continue
        if px > 1: msgs += 2; faces += 2 * NY * nz
        if pz > 1: msgs += 2; faces += 2 * NY * nx
    return msgs, faces, H
if __name__ == "__main__":
    import json
    from pathlib import Path
    sys.argv = ["x"]
    # measured MG sends / bytes per rank per step (long - short minus the non-MG halo plan), recomputed as v10proj.mg_counts does
    sys.path.insert(0, "bench/model"); import geometry  # noqa
    lj = lambda p: json.loads(Path(p).read_text())
    def med_long(d, n):
        recs = [(lj(Path(d) / f"{n}-long-r{r}" / "record" / "record.json"), Path(d) / f"{n}-long-r{r}" / "record" / "record.json") for r in (1, 2, 3)]
        return str(sorted(recs, key=lambda x: x[0]["points"][0]["median_time_per_step_s"])[1][1])
    g0halo = {"planes": None}
    import runpy
    with contextlib.redirect_stdout(io.StringIO()):
        m = runpy.run_path("results/o016proj/project_options.py") if False else None
    rows = []
    for b, (Nx, Nz) in PTS.items():
        d = "results/v10cal-m2/main"
        q = geometry.per_step(lj(med_long(d, b)), lj(Path(d) / f"{b}-short-r1" / "record" / "record.json"))
        rows.append((b, Nx, Nz, q))
    # the non-MG halo plan (momentum etc.) needs the variant's halo spec: take it from v10's table instead (sends, bytes, MG sends, MG bytes)
    tab = {}
    for line in Path("results/v10/out/proj.md").read_text().splitlines():
        if line.startswith("| base: main d5b3e50 |"):
            c = [x.strip() for x in line.strip("|").split("|")]
            tab[c[1]] = (float(c[3]), float(c[4].split()[0]) * 1e6)
    print("| block | MG sends | MG bytes | sum(level x nbr) | sum face cells | sends / (cyc x lvl-nbr) | bytes / (cyc x face cell) |")
    fm, fb = [], []
    for b, (Nx, Nz) in PTS.items():
        if b not in tab: continue
        ms, mb = tab[b]; msgs, faces, H = struct(Nx, Nz)
        a, c = ms / CYC / msgs, mb / CYC / faces
        fm.append(a); fb.append(c)
        print(f"| {b} | {ms:.0f} | {mb/1e6:.3f} MB | {msgs} | {faces} | {a:.2f} | {c:.2f} |")
    print(f"median: messages per (cycle x level x neighbour) {statistics.median(fm):.2f} (range {min(fm):.2f}-{max(fm):.2f}); "
          f"bytes per (cycle x level face cell) {statistics.median(fb):.2f} (range {min(fb):.2f}-{max(fb):.2f})")

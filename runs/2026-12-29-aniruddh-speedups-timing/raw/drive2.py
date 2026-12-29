"""Second clean series: A-076 and A-077 without A-075 (keep_lu = 0), with the rules of bench/perf_counterflow2d.py: 200x80, GRI, 4 ranks, three rounds, versions in turn."""
import sys, os
from pathlib import Path
R = Path.home() / "bespoke-solvers/results"
sys.path.insert(0, str(R / "filter"))
import perf_counterflow2d as pf
G = os.environ["WM_PROJECT_DIR"] + "/tutorials/combustion/reactingFoam/laminar/counterFlowFlame2D_GRI/constant"
real = pf.ours
pf.ours = lambda plan, p, out, tag: real({**plan, "solver": p["solver"], "args": p["base"]}, p, out, tag)      # every version has its own binary and settings files
def point(name, v, *extra):
    c = R / "ser6" / v / "solvers/counterflow2d/config"
    return {"code": "ours", "variant": name, "ranks": 4, "repeats": 3, "solver": str(R / "ser6" / v / "build/counterflow2d"),
            "base": [str(c / "one-reaction.ini"), str(c / "gri.ini"), f"reactions={G}/reactionsGRI", f"thermo={G}/thermo.compressibleGasGRI"], "args": ["nx=200", "ny=80", *extra]}
points = [point("two", "v-main"), point("cold", "v-cold", "keep_lu=0"), point("all", "v-all", "keep_lu=0")]
plan = {"machine": "aniruddh-lab-xeon4410t-1", "cpus": [10, 11, 12, 13], "end_time_s": 0.5, "solver": points[-1]["solver"], "args": points[-1]["base"] + ["nx=200", "ny=80"],
        "points": points, "load_log": str(R / "hostload/load.tsv"), "packages": [1]}
out = R / "ser6" / sys.argv[1]
out.mkdir()
pf.measure(plan, out, None)

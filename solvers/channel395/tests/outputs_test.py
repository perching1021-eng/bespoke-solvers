#!/usr/bin/env python3
"""Output contracts of build/channel395 (O-006): run.json and the profile CSVs.

  python3 tests/outputs_test.py        (ctest: solver_outputs)

Checks, on 1 and 4 ranks (40 steps from the noisy laminar start, statistics from step 10):
  1. run.json has the results bench/ relies on (steps, time_per_step_s, dt, cells) and the standard timer names
     (docs/performance-methodology.md section 7), and its config records the grid file's geometry.
  2. profile.csv equals an independent re-derivation from profiles.dat (centre per row, then fold; uv antisymmetric),
     to the precision of the text files.
  3. The two half-window files are consistent with the full window: U and u_tau^2 are the sample- and step-weighted
     means of the halves, and the windows join up (h1.t1 == h2.t0).
  4. 1 and 4 ranks give the same profiles (to 1e-9 relative; layouts differ only in round-off).
  5. bench/run_scaling.py --parser runjson and cases/channel395/validate/compare.py --halves run on the output.
  6. Adaptive dt (time.cfl = 1, A-007), 1 rank: run.json reports the mean dt and dt_min < dt_max <= time.dt_max, the solver tag
     says adaptive, and the full window is the *time*-weighted mean of the halves (weights t1 - t0).
  7. Multigrid span warning (A-022), 2 ranks, poisson.solver=mg: on 1 x 1 x 2 (span 1.24 on 40x50x30) run.json's mg_span_ratio
     is above 1.10 and the log has the WARN line; on 2 x 1 x 1 (span 1.02) neither. Neither run sets poisson.mg_precision, so
     run.json must report the default, mixed (ADR-0009 amendment 2, A-024).
  8. profile_face.csv (O-019), 1 and 4 ranks: uu, vv, ww equal a re-derivation from profiles.dat's face columns (uuf, wwf; vf, vvf at
     the y-faces yf, v_rms interpolated linearly to the centres and squared (A-063 C3), v = 0 on the top wall); U, uv and nut equal
     profile.csv's; uu, vv, ww differ
     from profile.csv's (the centre average filters them); the face halves exist.
  9. Telemetry (A-061 A5), 1 rank, multigrid, 8 steps with 3 warm-up steps, poisson.mg_fp64_shift=1 (A-054 puts level 0 in FP64, so
     the solver turns mixed off) and momentum.fused_stage=true: run.json says poisson_mg_precision double (the solver's mode, not the
     key); mg_solves counts the measured steps only (3 per step); restart.txt's precision line has momentum.fused_stage,
     momentum.reciprocal and projection.reciprocal (they change the rounding).
Env (set by ctest, as for run_tests.sh): BIN, GRID, OUT_DIR, MPIRUN, MPIRUN_FLAGS. Stdlib only.
"""
import json
import math
import os
import shlex
import subprocess
import sys
from pathlib import Path
from mpiflags import mpirun_flags

HERE = Path(__file__).resolve().parents[1]          # solvers/channel395
ROOT = HERE.parents[1]                              # repo root
BIN = Path(os.environ.get("BIN", HERE.parents[1] / "build"))
GRID = os.environ.get("GRID", str(BIN / "case" / "grid.dat"))
OUT = Path(os.environ.get("OUT_DIR", BIN / "test-out")) / "outputs"
MPIRUN = os.environ.get("MPIRUN", "mpirun")
MPIFLAGS = mpirun_flags(MPIRUN)   # A-066 (F1): ctest's, else Open MPI's oversubscribe option only with Open MPI
STEPS, START, EVERY = 40, 10, 5
fails = []


def check(ok, what):
    print(("PASS  " if ok else "FAIL  ") + what)
    if not ok:
        fails.append(what)
    return ok


def mpicmd(n, *args):
    return [MPIRUN, "-n", str(n), *shlex.split(MPIFLAGS), str(BIN / "channel395"), *args]


def run(cmd, **kw):
    p = subprocess.run(cmd, text=True, capture_output=True, timeout=600, **kw)
    if p.returncode != 0:
        print(f"command failed (rc={p.returncode}): {' '.join(map(str, cmd))}\n{p.stdout[-2000:]}\n{p.stderr[-2000:]}")
    return p


def read_csv(path):
    meta, names, rows = {}, None, []
    for line in Path(path).read_text().splitlines():
        if line.startswith("#"):
            if ":" in line:
                k, v = line[1:].split(":", 1)
                meta[k.strip()] = v.strip()
        elif names is None:
            names = line.split(",")
        else:
            rows.append([float(x) for x in line.split(",")])
    return meta, {n: [r[i] for r in rows] for i, n in enumerate(names)}


def averaging(meta):
    return dict(kv.strip().split("=") for kv in meta["averaging"].split(","))


def refold(dat_path, face=False):
    """profiles.dat (raw means per row, both walls) -> the CSV columns, computed independently. face: uu, ww from uuf, wwf."""
    rows = [[float(x) for x in l.split()] for l in Path(dat_path).read_text().splitlines() if not l.startswith("#")]
    ny = len(rows)
    y = [r[1] for r in rows]
    y0, y1 = 0.0, 2.0                                 # the case's walls (tools/make_grid.py default)
    col = {n: [r[2 + i] for r in rows] for i, n in enumerate("U V W uu vv ww uv uw vw nut uuf wwf vf vvf yf".split())}
    qu, qw = ("uuf", "wwf") if face else ("uu", "ww")
    vvf = [a - b * b for a, b in zip(col["vvf"], col["vf"])] + [0.0]   # face j (yf[j]); the top wall face: v = 0
    yf = col["yf"] + [y1]
    # A-063 (C3): v_rms (not the variance) linear in y between the faces, then squared
    rt = [math.sqrt(max(v, 0.0)) for v in vvf]
    vvc = [(rt[j] + (rt[j + 1] - rt[j]) * (y[j] - yf[j]) / (yf[j + 1] - yf[j])) ** 2 for j in range(ny)]
    c = {"U": col["U"], "nut": col["nut"],
         "uu": [a - b * b for a, b in zip(col[qu], col["U"])],
         "vv": vvc if face else [a - b * b for a, b in zip(col["vv"], col["V"])],
         "ww": [a - b * b for a, b in zip(col[qw], col["W"])],
         "uv": [a - b * d for a, b, d in zip(col["uv"], col["U"], col["V"])]}
    out = {k: [] for k in ["y_over_delta", "U", "uu", "vv", "ww", "uv", "nut"]}
    for j in range((ny + 1) // 2):
        jp = ny - 1 - j
        out["y_over_delta"].append(0.5 * ((y[j] - y0) + (y1 - y[jp])))
        for k in ["U", "uu", "vv", "ww", "nut"]:
            out[k].append(0.5 * (c[k][j] + c[k][jp]))
        out["uv"].append(0.5 * (c["uv"][j] - c["uv"][jp]))
    return out


def maxrel(a, b):
    scale = max(max(abs(x) for x in a), 1e-300)
    return max(abs(x - z) for x, z in zip(a, b)) / scale


def main():
    profiles = {}
    for n in (1, 4):
        od = OUT / f"np{n}"
        od.mkdir(parents=True, exist_ok=True)
        for f in od.glob("*"):
            f.unlink()
        p = run(mpicmd(n, "-grid", GRID, "-steps", str(STEPS), "-stats", str(START), "-every", str(EVERY),
                       "-log", "20", "-save", "1000", "-out", str(od)))
        if not check(p.returncode == 0, f"np{n}: channel395 runs"):
            continue
        # 1. run.json
        j = json.loads((od / "run.json").read_text())
        res, cfg, tim = j["results"], j["config"], j["timers"]
        check(res.get("steps") == STEPS and res.get("dt") == 0.3 and res.get("cells") == 60000
              and res.get("time_per_step_s", 0) > 0 and res.get("status") == "ok",
              f"np{n}: run.json results steps/dt/cells/time_per_step_s/status")
        need = {"step", "momentum", "sgs", "poisson", "halo", "stats", "io", "reduction", "transpose"}
        check(need <= set(tim) and tim["step"]["calls"] == STEPS - res["warmup_steps"],
              f"np{n}: run.json timers {sorted(need)}; 'step' counts the measured steps")
        parts = sum(tim[k]["mean"] for k in ("momentum", "sgs", "poisson", "halo", "stats", "io", "reduction"))
        check(parts <= tim["step"]["mean"] * 1.0001, f"np{n}: phase timers sum to <= step ({parts:.4f} <= {tim['step']['mean']:.4f} s)")
        check(0 <= tim["transpose"]["mean"] <= tim["poisson"]["mean"] * 1.0001,
              f"np{n}: transpose is part of poisson ({tim['transpose']['mean']:.4f} <= {tim['poisson']['mean']:.4f} s)")
        check(cfg.get("grid.ny", "").startswith("50") and cfg.get("grid.y_ratio", "").startswith("10.70")
              and cfg.get("time.steps") == str(STEPS), f"np{n}: run.json config records grid geometry and settings")
        # 2. profile.csv == re-derivation from profiles.dat
        meta, d = read_csv(od / "profile.csv")
        ref = refold(od / "profiles.dat")
        worst = max(maxrel(ref[k], d[k]) for k in ref)
        # Both files carry 11 significant digits; centring (<uu> - U^2) cancels up to ~1e3, hence 1e-6.
        check(worst < 1e-6, f"np{n}: profile.csv == centred+folded profiles.dat (max rel diff {worst:.1e})")
        check(all(k in meta for k in ("case", "solver", "nu", "delta", "u_tau", "averaging")),
              f"np{n}: profile.csv header has case/solver/nu/delta/u_tau/averaging")
        check(d["uv"][len(d["uv"]) // 2] < 0, f"np{n}: uv has the lower wall's sign (negative)")
        # 8. face-variance profile (O-019)
        fm, fd = read_csv(od / "profile_face.csv")
        fref = refold(od / "profiles.dat", face=True)
        fworst = max(maxrel(fref[k], fd[k]) for k in ("uu", "vv", "ww"))
        same = max(maxrel(d[k], fd[k]) for k in ("y_over_delta", "U", "uv", "nut"))
        check(fworst < 1e-6 and same == 0 and "statistic" in fm,
              f"np{n}: profile_face.csv uu, vv, ww == profiles.dat face moments (max rel {fworst:.1e}); U, uv, nut as profile.csv")
        check(all(maxrel(fd[k], d[k]) > 1e-6 for k in ("uu", "vv", "ww"))
              and (od / "profile_face_h1.csv").exists() and (od / "profile_face_h2.csv").exists(),
              f"np{n}: face uu, vv, ww differ from the centre-averaged ones; face halves written")
        # 3. halves vs full window
        m1, h1 = read_csv(od / "profile_h1.csv")
        m2, h2 = read_csv(od / "profile_h2.csv")
        a, a1, a2 = averaging(meta), averaging(m1), averaging(m2)
        n1, n2 = int(a1["samples"]), int(a2["samples"])
        s1, s2 = int(a1["steps"]), int(a2["steps"])
        check(n1 + n2 == int(a["samples"]) == (STEPS - START) // EVERY and s1 + s2 == int(a["steps"]) == STEPS - START
              and a1["t0"] == a["t0"] and a1["t1"] == a2["t0"] and a2["t1"] == a["t1"],
              f"np{n}: half windows partition the full window ({n1}+{n2} samples, {s1}+{s2} steps)")
        um = [(n1 * x + n2 * z) / (n1 + n2) for x, z in zip(h1["U"], h2["U"])]
        ut = lambda m: float(m["u_tau"].split()[0])
        ut2 = (s1 * ut(m1) ** 2 + s2 * ut(m2) ** 2) / (s1 + s2)
        check(maxrel(d["U"], um) < 1e-9 and abs(ut2 / ut(meta) ** 2 - 1) < 1e-8,
              f"np{n}: full U and u_tau^2 are the weighted means of the halves")
        profiles[n] = d
    # 4. layout independence
    if 1 in profiles and 4 in profiles:
        worst = max(maxrel(profiles[1][k], profiles[4][k]) for k in profiles[1])
        check(worst < 1e-9, f"1 vs 4 ranks: same profiles (max rel diff {worst:.1e})")
    # 5. the harness and the validation script on this output
    od = OUT / "harness"
    cmd = " ".join([shlex.quote(MPIRUN), "-n {np}", MPIFLAGS, shlex.quote(str(BIN / "channel395")), "-grid",
                    shlex.quote(GRID), "-steps 20 -stats 10 -every 5 -out {out}"])
    p = run([sys.executable, str(ROOT / "bench" / "run_scaling.py"), "--parser", "runjson", "--np", "1,2",
             "--repeats", "1", "--machine", "ci", "--slug", "o006-test", "--outdir", str(od), "--cmd", cmd])
    if check(p.returncode == 0, "bench/run_scaling.py --parser runjson runs on channel395"):
        rec = json.loads(next(od.rglob("record.json")).read_text())
        mr = [pt["median_run"] for pt in rec["points"]]
        check(all(r["steps"] == 20 and r["cells"] == 60000 and r["dt"] == 0.3 and r["time_per_step_s"] > 0 for r in mr),
              "record.json: steps, cells, dt, time_per_step_s from run.json at np 1 and 2")
    if (OUT / "np4" / "profile_h2.csv").exists():
        o4 = OUT / "np4"
        p = run([sys.executable, str(ROOT / "cases" / "channel395" / "validate" / "compare.py"),
                 "--sim", str(o4 / "profile.csv"), "--label", "ours",
                 "--halves", "ours", str(o4 / "profile_h1.csv"), str(o4 / "profile_h2.csv"), "--out", str(OUT / "val")])
        if check(p.returncode == 0, "compare.py --sim profile.csv --halves h1 h2 runs"):
            e = json.loads((OUT / "val" / "errors.json").read_text())["runs"]["ours"]
            check(all(math.isfinite(e["sigma"][q]) for q in e["sigma"]) and e["avg_window_eddy_turnovers"] is not None,
                  "errors.json has sigma for every quantity and the averaging window")
    # 6. adaptive dt: time-weighted statistics
    od = OUT / "adaptive"
    od.mkdir(parents=True, exist_ok=True)
    for f in od.glob("*"):
        f.unlink()
    p = run(mpicmd(1, "-grid", GRID, "-steps", str(STEPS), "-stats", str(START), "-every", str(EVERY), "--set", "time.cfl=1",
                   "-log", "20", "-save", "1000", "-out", str(od)))
    if check(p.returncode == 0, "adaptive: channel395 runs with time.cfl=1"):
        res = json.loads((od / "run.json").read_text())["results"]
        check(0 < res["dt_min"] < res["dt_max"] <= 1.0 and abs(res["dt"] * STEPS / res["sim_time_end"] - 1) < 1e-6,
              f"adaptive: run.json dt is the mean step ({res['dt']:.4f}), dt_min < dt_max <= time.dt_max")
        meta, d = read_csv(od / "profile.csv")
        m1, h1 = read_csv(od / "profile_h1.csv")
        m2, h2 = read_csv(od / "profile_h2.csv")
        check("adaptive" in meta["solver"], f"adaptive: profile.csv solver tag says so ({meta['solver']})")
        a1, a2 = averaging(m1), averaging(m2)
        w1, w2 = float(a1["t1"]) - float(a1["t0"]), float(a2["t1"]) - float(a2["t0"])
        um = [(w1 * x + w2 * z) / (w1 + w2) for x, z in zip(h1["U"], h2["U"])]
        ut = lambda m: float(m["u_tau"].split()[0])
        ut2 = (w1 * ut(m1) ** 2 + w2 * ut(m2) ** 2) / (w1 + w2)
        # t0/t1 carry 6 decimals, so the weights are good to ~1e-7 relative over this short window
        check(maxrel(d["U"], um) < 1e-6 and abs(ut2 / ut(meta) ** 2 - 1) < 1e-6,
              f"adaptive: full U and u_tau^2 are the time-weighted means of the halves (w {w1:.3f}, {w2:.3f})")
    # 7. multigrid span warning (A-022): explicit grids, so the check does not depend on the auto chooser
    for tag, grid_set, want in (("1x1x2", "run.dims=1,2", True), ("2x1x1", "run.px=2", False)):
        od = OUT / f"span-{tag}"
        od.mkdir(parents=True, exist_ok=True)
        for f in od.glob("*"):
            f.unlink()
        p = run(mpicmd(2, "-grid", GRID, "-steps", "4", "-stats", "2", "-every", "1", "-log", "2", "-save", "1000",
                       "-out", str(od), "--set", "poisson.solver=mg", "--set", "poisson.mg_tol=0",
                       "--set", "poisson.mg_max_cycles=2", "--set", grid_set))
        if check(p.returncode == 0, f"span {tag}: channel395 runs with poisson.solver=mg and {grid_set}"):
            sp = json.loads((od / "run.json").read_text())["results"]["mg_span_ratio"]
            warned = any("WARN" in ln and "multigrid span" in ln for ln in (p.stdout + p.stderr).splitlines())
            check(warned == want and (sp > 1.10) == want,
                  f"span {tag}: mg_span_ratio {sp:.3f}, warning {'printed' if warned else 'absent'} "
                  f"(expected {'a warning' if want else 'none'})")
            pr = json.loads((od / "run.json").read_text())["results"].get("poisson_mg_precision")
            check(pr == "mixed", f"span {tag}: default poisson.mg_precision is mixed (run.json says {pr})")
    # 9. telemetry (A-061 A5)
    od = OUT / "telemetry"
    od.mkdir(parents=True, exist_ok=True)
    for f in od.glob("*"):
        f.unlink()
    p = run(mpicmd(1, "-grid", GRID, "-steps", "8", "-warmup", "3", "-stats", "1000000", "-log", "4", "-save", "8", "-out", str(od),
                   "--set", "poisson.solver=mg", "--set", "poisson.mg_tol=0", "--set", "poisson.mg_max_cycles=2",
                   "--set", "poisson.mg_fp64_shift=1", "--set", "momentum.fused_stage=true"))
    if check(p.returncode == 0, "telemetry: channel395 runs with poisson.mg_fp64_shift=1, momentum.fused_stage=true"):
        res = json.loads((od / "run.json").read_text())["results"]
        check(res.get("poisson_mg_precision") == "double",
              f"telemetry: poisson_mg_precision is the solver's mode, double (run.json says {res.get('poisson_mg_precision')})")
        check(res.get("mg_solves") == 3 * (8 - 3),
              f"telemetry: mg_solves counts the 5 measured steps only, 3 solves each (run.json says {res.get('mg_solves')})")
        prec = next((ln.split(" ", 1)[1] for ln in (od / "restart.txt").read_text().splitlines() if ln.startswith("precision ")), "")
        check(all(k in prec for k in ("momentum.fused_stage=true", "momentum.reciprocal=", "projection.reciprocal=")),
              f"telemetry: restart.txt precision line has the rounding keys ({prec})")
    print(f"{'FAILED' if fails else 'OK'}: {len(fails)} failure(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())

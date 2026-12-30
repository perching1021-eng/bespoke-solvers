#!/usr/bin/env python3
"""Runs our solver for the scorecard of ADR-0010, once: the first run after the freeze counts. Standard library only.

  scored_runs.py --clone DIR --binary FILE --commit HASH --tutorials DIR --cpus 10,11,12,13 --out DIR --run gri:main [--run gri:finer ...]

--clone      a clean checkout of the frozen commit; the settings files are read from it
--tutorials  OpenFOAM's tutorials/combustion/reactingFoam/laminar, for the mechanisms
--run        VARIANT:PART. main: the scored mesh; main-no-reuse: the same with keep_rate = 0 (gri only); finer: the next finer mesh (refinement rule);
             tutorial-mesh: 0.1 m/s on the mesh of OpenFOAM's tutorial (printed next to the headline); holdout, holdout-no-reuse: inlets at 0.2 m/s, on the hold-out's mesh;
             holdout-tutorial-mesh, holdout-tutorial-mesh-no-reuse (gri only): the same on the tutorial's mesh, printed next to it. Meshes come from bench/eval/counterflow2d.json
--spec       the evaluation's file, if it is not bench/eval/counterflow2d.json of this checkout
--trial      for testing this script: the scored mesh is halved and the finer one quartered, so no scored mesh is touched; the results are marked as a trial, and
             no hold-out is possible

It refuses to start if the checkout is not clean, if the binary was built from another commit, or if a run of that name exists in DIR. DIR gets, per run, the
solver's log and snapshots, and runs.json with every run in order: what the scorer's manifest needs ("ours" and "frozen.runs").
  scored_runs.py --manifest DIR/runs.json[,DIR2/runs.json] --variant gri --log "DECISION: ..."      prints the scorer's manifest; accuracy and perf paths are filled in by hand

A run that fails is kept and listed as void with its exit code; a new try needs --again REASON, which is listed too.
"""
import argparse, json, os, re, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PARTS = {"main": ("headline_mesh", False), "main-no-reuse": ("headline_mesh", True), "finer": ("finer_mesh", False), "holdout": ("holdout_mesh", False), "holdout-no-reuse": ("holdout_mesh", True),
         "tutorial-mesh": ("tutorial_mesh", False), "holdout-tutorial-mesh": ("holdout_shown_mesh", False), "holdout-tutorial-mesh-no-reuse": ("holdout_shown_mesh", True)}


def fail(text):
    sys.exit("scored_runs: " + text)


def command(a, spec, variant, part, out):
    key, plain = PARTS[part]
    nx, ny = map(int, spec["variants"][variant][key].split("x"))
    if a.trial:
        cut = 4 if part == "finer" else 2
        nx, ny = nx // cut, ny // cut
    config, tut = a.clone / "solvers/counterflow2d/config", a.tutorials
    files = [config / "one-reaction.ini"] + ([config / "gri.ini"] if variant == "gri" else [])
    chem = ([tut / "counterFlowFlame2D_GRI/constant/reactionsGRI", tut / "counterFlowFlame2D_GRI/constant/thermo.compressibleGasGRI"] if variant == "gri"
            else [a.clone / "solvers/counterflow2d/tests/data/one-reaction" / n for n in ("reactions", "thermo")])
    extra = [f"nx={nx}", f"ny={ny}", f"out={out}", f"elements={a.elements}"] + (["keep_rate=0"] if plain else [])
    if part.startswith("holdout"):
        extra += [f"{k}={v:g}" for k, v in spec["holdout_settings"].items()]
    pin = 'c=(%s); exec taskset -c ${c[${OMPI_COMM_WORLD_RANK:-0}]} "$@"' % " ".join(a.cpus)
    return ["mpirun", "--bind-to", "none", "-np", str(len(a.cpus)), "bash", "-c", pin, "pin", str(a.binary), *map(str, files), f"reactions={chem[0]}", f"thermo={chem[1]}", *extra]


def read_log(text):
    """What the scorer's manifest needs from a finished run."""
    s, c = re.search(r"^SETTINGS (.*)$", text, re.M), re.search(r"^COMMIT (\S+)$", text, re.M)
    end, last = re.search(r"^END .* wall (\S+) s;.*largest mass error (\S+) at", text, re.M), re.findall(r"^\d+ t (\S+) dt", text, re.M)
    totals = re.search(r"^LARGEST error of an element's total[^:]*:(.*)$", text, re.M)
    if not (s and c and end and last):
        return None
    return {"settings": json.loads(s[1].replace(str(Path.home()), "~")), "commit": c[1], "max_mass_error": abs(float(end[2])), "end_time_s": float(last[-1]), "wall_s_not_a_timing": float(end[1]),
            "max_element_error": {e: abs(float(x)) for e, x in re.findall(r"([A-Z][A-Za-z]?) (\S+) at", totals[1])} if totals else None}


def manifest(runs, variant, log):
    """The parts of the scorer's manifest that come from our runs."""
    runs = [r for r in runs if r["variant"] == variant]
    good = [r for r in runs if not r.get("void")]
    if any(r["trial"] for r in runs):
        fail("a trial is no scored run")
    if len({r["part"] for r in good}) != len(good) or len({r["commit"] for r in good}) != 1:
        fail("a part has two runs that count, or the runs are of different commits")
    return {"variant": variant, "accuracy": {}, "perf": None,
            "ours": {r["part"]: {k: r[k] for k in ("settings", "commit", "max_mass_error", "max_element_error")} for r in good if r["part"] in ("main", "holdout", "finer", "tutorial-mesh", "holdout-tutorial-mesh")},
            "frozen": {"commit": good[0]["commit"], "log": log, "runs": [{k: r[k] for k in ("part", "name", "void", "again") if k in r} for r in sorted(runs, key=lambda r: r["started"])]}}


def self_test():
    log = """COMMIT abc
SETTINGS {"nx": "200", "keep_rate": "1", "out": "HOME/x"}
83 t 0.02 dt 0.0004 Tmax 1844.7
99 t 0.5 dt 0.0004 Tmax 1950.0
LARGEST error of an element's total over all steps, over the mass of the gas: C -2.09e-04 at 0.0019 s; N -1.74e-03 at 4.6e-05 s;
END steps 99 ranks 4 (4 x 1) wall 41.5 s; slowest rank: chemistry 24.7; per step: stages 11.0 iterations 8.0; largest mass error 1.70e-03 at 4.644e-05 s
""".replace("HOME", str(Path.home()))
    got = read_log(log)
    want = {"settings": {"nx": "200", "keep_rate": "1", "out": "~/x"}, "commit": "abc", "max_mass_error": 1.7e-3, "end_time_s": 0.5, "wall_s_not_a_timing": 41.5, "max_element_error": {"C": 2.09e-4, "N": 1.74e-3}}
    spec = json.loads((ROOT / "bench/eval/counterflow2d.json").read_text()) if (ROOT / "bench/eval/counterflow2d.json").exists() else {
        "variants": {"gri": {"headline_mesh": "200x80", "finer_mesh": "400x160", "holdout_mesh": "200x80", "holdout_shown_mesh": "100x40", "tutorial_mesh": "100x40"}, "one-reaction": {"headline_mesh": "400x160", "finer_mesh": "800x320", "holdout_mesh": "400x160", "tutorial_mesh": "100x40"}},
        "holdout_settings": {"fuel_velocity": 0.2, "air_velocity": 0.2}}
    a = argparse.Namespace(trial=False, clone=Path("/c"), tutorials=Path("/t"), cpus=["1", "2"], binary=Path("/b"), elements=1)
    main, plain, hold, one = (command(a, spec, v, p, "o") for v, p in (("gri", "main"), ("gri", "main-no-reuse"), ("gri", "holdout"), ("one-reaction", "finer")))
    small = command(a, spec, "one-reaction", "tutorial-mesh", "o")
    a0 = argparse.Namespace(**vars(a)); a.trial = True
    cases = [("the log is read", got, want), ("a log without its end is no result", read_log(log[:200]), None),
             ("the scored mesh", [x for x in main if x[:2] in ("nx", "ny")], ["nx=200", "ny=80"]), ("the tutorial's mesh", [x for x in small if x[:2] in ("nx", "ny") or "velocity" in x], ["nx=100", "ny=40"]), ("only the plain run has keep_rate = 0", ("keep_rate=0" in main, "keep_rate=0" in plain), (False, True)),
             ("the hold-out's inlets", [x for x in hold if "velocity" in x], ["fuel_velocity=0.2", "air_velocity=0.2"]), ("the hold-out is on the scored mesh, and once more on the tutorial's", [[x for x in command(a0, spec, "gri", p, "o") if x[:2] in ("nx", "ny") or x.startswith("keep_rate")] for p in ("holdout", "holdout-tutorial-mesh-no-reuse")],
              [["nx=200", "ny=80"], ["nx=100", "ny=40", "keep_rate=0"]]), ("only the hold-out has them", any("velocity" in x for x in main + plain + one), False),
             ("one reaction does not read gri.ini", (any("gri.ini" in x for x in one), any("gri.ini" in x for x in main)), (False, True)),
             ("a trial touches no scored mesh", [[x for x in command(a, spec, "gri", p, "o") if x[:2] in ("nx", "ny")] for p in ("main", "finer")], [["nx=100", "ny=40"]] * 2)]
    run = lambda part, start, **k: {"variant": "gri", "part": part, "name": part, "trial": False, "started": start, **(k or {**got, "commit": "c"})}
    m = manifest([run("main", "2"), run("main", "1", void="crash"), run("main-no-reuse", "3"), {**run("main", "4"), "variant": "one-reaction"}], "gri", "DECISION: x")
    cases += [("the manifest holds the run that counts", (list(m["ours"]), m["ours"]["main"]["max_mass_error"], m["frozen"]["commit"]), (["main"], 1.7e-3, "c")),
              ("and every run, in order", [(r["part"], r.get("void")) for r in m["frozen"]["runs"]], [("main", "crash"), ("main", None), ("main-no-reuse", None)])]
    bad = [f"{n}: {g}" for n, g, w in cases if g != w]
    print(f"self-test: {len(cases) - len(bad)} of {len(cases)} cases right" + "".join(f"\n  wrong: {b}" for b in bad))
    return 1 if bad else 0


def main():
    if sys.argv[1:] == ["--self-test"]:
        return self_test()
    if sys.argv[1:2] == ["--manifest"]:
        ap = argparse.ArgumentParser()
        for o in ("--manifest", "--variant", "--log"):
            ap.add_argument(o, required=True)
        a = ap.parse_args()
        print(json.dumps(manifest([r for f in a.manifest.split(",") for r in json.loads(Path(f).read_text())], a.variant, a.log), indent=1))
        return 0
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for o in ("--clone", "--binary", "--tutorials", "--out"):
        ap.add_argument(o, type=Path, required=True)
    ap.add_argument("--commit", required=True)
    ap.add_argument("--cpus", type=lambda s: s.split(","), required=True)
    ap.add_argument("--run", action="append", required=True)
    ap.add_argument("--elements", type=int, default=1, help="measure the element totals (changes nothing else)")
    ap.add_argument("--again", help="why a void run is repeated")
    ap.add_argument("--trial", action="store_true")
    ap.add_argument("--spec", type=Path, default=ROOT / "bench/eval/counterflow2d.json")
    a = ap.parse_args()
    a.clone, a.binary, a.tutorials, a.out = (p.resolve() for p in (a.clone, a.binary, a.tutorials, a.out))
    spec = json.loads(a.spec.read_text())
    runs = [tuple(r.split(":", 1)) for r in a.run]
    for v, p in runs:
        if v not in spec["variants"] or p not in PARTS or PARTS[p][0] not in spec["variants"][v] or (v != "gri" and p.endswith("no-reuse")):
            fail(f"no such run: {v}:{p}")
        if a.trial and p.startswith("holdout"):
            fail("the hold-out is never a trial")
    if len(a.commit) != 40:
        fail("give the full commit")
    git = lambda *c: subprocess.run(["git", "-C", str(a.clone), *c], capture_output=True, text=True, check=True).stdout.strip()
    if git("rev-parse", "HEAD") != a.commit or git("status", "--porcelain", "--untracked-files=no"):
        fail("the checkout is not a clean copy of that commit")
    a.out.mkdir(parents=True, exist_ok=True)
    listing = a.out / "runs.json"
    done = json.loads(listing.read_text()) if listing.exists() else []
    for v, p in runs:
        before = [r for r in done if (r["variant"], r["part"]) == (v, p)]
        if any(not r.get("void") for r in before):
            fail(f"{v}:{p} has a run that counts; the first one is the only one")
        if before and not a.again:
            fail(f"{v}:{p} has a void run; say why it is repeated with --again")
        name = f"{'trial-' if a.trial else ''}{v}-{p}" + (f"-{len(before) + 1}" if before else "")
        cmd = command(a, spec, v, p, a.out / name)
        rec = {"variant": v, "part": p, "name": name, "trial": a.trial, "started": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "command": " ".join(cmd[cmd.index("pin") + 1:]).replace(str(Path.home()), "~"),
               **({"again": a.again} if before else {}), "void": "not finished"}
        done.append(rec); listing.write_text(json.dumps(done, indent=1))
        with open(a.out / f"{name}.log", "w") as f:
            proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT)
            while proc.poll() is None:                    # a binary from another commit is stopped at once
                m = re.search(r"^COMMIT (\S+)$", (a.out / f"{name}.log").read_text(errors="replace")[:4000], re.M)
                if m and m[1] != a.commit:
                    proc.terminate(); proc.wait(); rec["void"] = f"the binary is from {m[1]}"
                    listing.write_text(json.dumps(done, indent=1)); fail(rec["void"])
                time.sleep(1)
        got = read_log((a.out / f"{name}.log").read_text(errors="replace"))
        rec["ended"] = time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())
        if proc.returncode or not got:
            rec["void"] = f"exit code {proc.returncode}, " + ("finished" if got else "no complete log")
        elif got["commit"] != a.commit:
            rec["void"] = f"the binary is from {got['commit']}"
        else:
            del rec["void"]; rec.update(got)
        listing.write_text(json.dumps(done, indent=1))
        print(name, rec.get("void", f"done: largest mass error {got and got['max_mass_error']}, elements {got and got['max_element_error']}"), flush=True)
        if "void" in rec:
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

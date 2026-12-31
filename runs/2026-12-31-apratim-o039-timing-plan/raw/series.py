#!/usr/bin/env python3
"""O-039: times the changes that wait for the scorecards, with the rules of bench/perf_counterflow2d.py, and applies the decision rules, which are fixed here before any time is seen.

  series.py run  A|B|C --bench REPO/bench --dir BUILDS --out DIR --setup SETUP.json [--between CMD] [--chosen c32] [--only gri-8,one-4]
                                                                OpenFOAM's environment loaded (its GRI files)
  series.py judge A|B|C DIR/perf.json [REPEAT/perf.json] [--chosen c32]     places that were repeated (run --only) replace the first ones, whatever they show
  series.py length            the expected time
  series.py self-test

SETUP.json: the entries machine, cpus, load_log, packages of the plan of the scorecards' timing. BUILDS: made by build.sh.
"""
import argparse, json, os, statistics as st, sys
from pathlib import Path

STACK, CHEM, RANKS, REPEATS, LIMIT, GAIN = ["frozen", "rows", "halo", "v2"], ["c64", "c64w", "c32", "c32w"], [1, 2, 4, 8], 5, 0.05, 0.05
SECONDS = {("gri", 1): 129, ("gri", 2): 71, ("gri", 4): 41, ("gri", 8): 26, ("one", 1): 25, ("one", 2): 14, ("one", 4): 8, ("one", 8): 6}      # GRI: measured with the frozen solver; one reaction: a guess
OVERHEAD = 95                                                                                                                                 # per run: 60 s pre-burn, cool-down, load check


def points(series, chosen=None):
    """[(chemistry, ranks, build)] in the order they are run; the builds that are compared come directly after one another."""
    if series == "A":
        return [(c, n, b) for c in ("gri", "one") for n in RANKS[::-1] for b in STACK]
    if series == "B":
        return [("gri", 4, b) for b in CHEM]
    return [(c, n, b) for c in ("gri", "one") for n in (8, 1) for b in ("c64", chosen)]


def run(a):
    sys.path.insert(0, str(Path(a.bench).resolve()))
    import perf_counterflow2d as pf
    d, gri = Path(a.dir).resolve(), os.environ["WM_PROJECT_DIR"] + "/tutorials/combustion/reactingFoam/laminar/counterFlowFlame2D_GRI/constant"
    def args(chem, build):
        s = d / ("chem" if build in CHEM else build) / "solvers/counterflow2d"
        one = s / "tests/data/one-reaction"
        return ([f"{s}/config/one-reaction.ini"] + ([f"{s}/config/gri.ini", f"reactions={gri}/reactionsGRI", f"thermo={gri}/thermo.compressibleGasGRI"] if chem == "gri" else [f"reactions={one}/reactions", f"thermo={one}/thermo"])
                + ["nx=200", "ny=80"])
    real = pf.ours
    pf.ours = lambda plan, p, out, tag: real({**plan, "solver": p["solver"], "args": p["base"]}, p, out, tag)                                 # every build has its own binary and settings files
    pts = [{"code": "ours", "variant": f"{c}-{b}", "ranks": n, "repeats": REPEATS, "solver": f"{d}/build/{b}/counterflow2d", "base": args(c, b)} for c, n, b in points(a.series, a.chosen) if not a.only or f"{c}-{n}" in a.only.split(",")]
    for p in pts:
        if not os.access(p["solver"], os.X_OK):
            sys.exit(f"no binary {p['solver']}")
    plan = {**json.loads(Path(a.setup).read_text()), "end_time_s": 0.5, "solver": f"{d}/build/frozen/counterflow2d", "args": args("gri", "frozen"), "points": pts}      # solver and args here: the pre-burn, the same for all
    out = Path(a.out).resolve(); out.mkdir(parents=True)
    pf.measure(plan, out, a.between)


def judge(series, perfs, chosen=None):
    """Prints the table and the decision. Returns {what: verdict}."""
    t = {(*p["variant"].split("-"), p["ranks"]): p["seconds"] for perf in perfs for p in perf["points"]}
    med = lambda c, b, n: st.median(t[c, b, n])
    spread = lambda c, b, n: (max(t[c, b, n]) - min(t[c, b, n])) / med(c, b, n)
    places = list(dict.fromkeys((c, n) for c, n, _ in points(series, chosen)))
    builds = list(dict.fromkeys(b for *_, b in points(series, chosen)))
    bad = []
    for c, n in places:
        for b in builds:
            if len(t.get((c, b, n), [])) < REPEATS or spread(c, b, n) > LIMIT:
                bad.append((c, n)); print(f"{c} {n} ranks, {b}: too few runs that count, or spread above {100 * LIMIT:g} %")
    if bad:
        return {"repeat, with all its builds": sorted(set(bad))}
    for c, n in places:
        print(f"{c} {n} ranks: " + ", ".join(f"{b} {med(c, b, n):.2f} s ({100 * spread(c, b, n):.1f} %)" for b in builds))
    def slower(a, b):                                        # where b's median is later than a's by more than the larger of the two spreads
        return [f"{c} {n} ranks: {100 * (med(c, b, n) / med(c, a, n) - 1):+.1f} %" for c, n in places if med(c, b, n) / med(c, a, n) - 1 > max(spread(c, a, n), spread(c, b, n))]
    if series == "A":
        v, ok = {}, True
        for a, b in zip(STACK, STACK[1:]):
            s = slower(a, b) + ([x + " against frozen" for x in slower("frozen", b)] if a != "frozen" else [])
            ok = ok and not s                                # a step stands on the ones before it
            v[b] = "merge" if ok else "wait: " + ("; ".join(s) or "a step below it waits")
        return v
    if series == "B":
        m = {b: med("gri", b, 4) for b in CHEM}
        wide, best32 = m["c64w"] <= (1 - GAIN) * m["c64"], min(("c32", "c32w"), key=m.get)
        best64 = min(("c64", "c64w"), key=m.get)
        return {"32 bits": m[best32] <= (1 - GAIN) * m[best64], "wider batch in 64 bits": wide, "chosen": best32 if m[best32] <= (1 - GAIN) * m[best64] else "c64w" if wide else "c64"}
    s = slower("c64", chosen)
    return {chosen: "merge" if not s else "wait: " + "; ".join(s)}


def length():
    total = 0
    for s in "ABC":
        q = [SECONDS[c, n] + OVERHEAD for c, n, _ in points(s, "c32")]
        total += sum(q) * REPEATS
        print(f"{s}: {len(q)} points, {len(q) * REPEATS} runs, {sum(q) * REPEATS / 3600:.1f} h")
    print(f"all: {total / 3600:.1f} h")


def self_test():
    def perf(series, chosen=None, **factor):                 # made-up times with a spread of 1 %; factor: gri_v2_8=1.02
        return [{"points": [{"variant": f"{c}-{b}", "ranks": n, "seconds": [SECONDS[c, n] * factor.get(f"{c}_{b}_{n}", factor.get(b, 1)) * (1 + e) for e in (0, .005, -.005, .002, -.002)]} for c, n, b in points(series, chosen)]}]
    shaky = perf("A"); shaky[0]["points"][0]["seconds"][0] *= 1.12
    few = perf("A"); few[0]["points"][5]["seconds"].pop()
    for name, got, want in [
        ("nothing changes", judge("A", perf("A")), {"rows": "merge", "halo": "merge", "v2": "merge"}),
        ("one place slower", list(judge("A", perf("A", one_halo_8=1.02)).values())[1][:4], "wait"),
        ("the steps above wait as well", judge("A", perf("A", one_halo_8=1.02))["v2"][:4], "wait"),
        ("the step below does not", judge("A", perf("A", one_halo_8=1.02))["rows"], "merge"),
        ("small losses that add up", judge("A", perf("A", rows=1.005, halo=1.0095, v2=1.0145))["v2"][:4], "wait"),
        ("a shaky place", judge("A", shaky), {"repeat, with all its builds": [("gri", 8)]}),
        ("a shaky place, repeated", judge("A", shaky + [{"points": perf("A")[0]["points"][:4]}])["v2"], "merge"),
        ("a run too few", judge("A", few), {"repeat, with all its builds": [("gri", 4)]}),
        ("wide only", judge("B", perf("B", c64w=.94, c32=.92, c32w=.91))["chosen"], "c64w"),
        ("32 bits", judge("B", perf("B", c64w=.94, c32=.83, c32w=.76))["chosen"], "c32w"),
        ("neither", judge("B", perf("B", c64w=.96, c32=.93, c32w=.94))["chosen"], "c64"),
        ("chosen is slower somewhere", judge("C", perf("C", "c32w", one_c32w_8=1.03), "c32w")["c32w"][:4], "wait")]:
        if got != want:
            sys.exit(f"self-test: {name}: {got}, not {want}")
    print("self-test: ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["run", "judge", "length", "self-test"]); ap.add_argument("series", nargs="?", choices=list("ABC")); ap.add_argument("perf", nargs="*")
    for o in ("bench", "dir", "out", "setup", "between", "chosen", "only"):
        ap.add_argument("--" + o)
    a = ap.parse_args()
    if a.series == "C" and a.chosen not in CHEM[1:]:
        ap.error("C needs --chosen, from B")
    if a.what == "judge":
        for k, v in judge(a.series, [json.loads(Path(f).read_text()) for f in a.perf], a.chosen).items():
            print(f"{k}: {v}")
    else:
        {"run": lambda: run(a), "length": length, "self-test": self_test}[a.what]()

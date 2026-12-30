#!/usr/bin/env python3
"""Scorecard for counterflow2d (ADR-0010): says whether a speed-up is CLAIMABLE, and why not. Standard library only.

  python3 bench/score_counterflow2d.py --manifest FILE [--spec bench/eval/counterflow2d.json]      exit 0 only if CLAIMABLE
  python3 bench/score_counterflow2d.py --self-test

The manifest is JSON; paths are relative to it:
  variant    "one-reaction" or "gri"
  accuracy   {main, holdout, finer}: accuracy.json of cases/counterflow2d/accuracy.py. main and holdout hold the runs "ours" and "openfoam" (the
             baseline on the TUTORIAL mesh, which sets the bar), and may hold "openfoam-scored" (the timed run; printed). finer holds "ours" on the next finer mesh. With chemistry reused (keep_rate > 0), main and holdout also hold "ours-no-reuse"
  ours       {main, holdout, finer}: {settings: {key: value}, commit, max_mass_error, max_element_error: {C: ..., H: ..., O: ..., N: ...}} of our three runs
  frozen     {commit, log, runs: [{part, name, void}]}: the frozen solver, the DECISION: log line that says so, and EVERY accuracy run made since, in
             order. part is main, holdout or finer; void is why a run does not count (a crash, a wrong setting; never its result), else absent
  perf       perf.json: {machine, points: [{code: "ours" | "openfoam", variant, mesh, ranks, end_time_s, seconds: [...], conditions: {aslr_off,
             pre_burn_s, output_off, load_before: [...], throttled_ms: [...]}}]}. variant is the spec's baseline for openfoam, "headline" for ours, "no-reuse" for ours
             without reuse; any other variant is printed, not gated. Our points also have {commit, settings}, which must be the frozen commit and the
             scored run's settings. OpenFOAM's have {version, changes: ["system/controlDict:writeInterval", ...]}, every entry that is not as shipped
             discarded: [{seconds, started, why}] are the runs that don't count; all are printed
  perf_fallback   only if the series in perf, from the machine with all rank counts, stays incomplete: the perf.json files of the two machines with
             up to 4 ranks. Both must be complete; the lower speed-up is the result (ADR-0010, 6)
"""
import argparse, copy, json, statistics, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cases/counterflow2d"))
from accuracy import asymmetry, not_faded, species, species_line, start_line, step_part
PASS, FAIL, INC = "PASS", "FAIL", "INCOMPLETE"
REUSE = ("keep_rate",)                        # 0: every cell integrated every step (keep_cold only acts on keep_rate)


class Card:
    def __init__(self):
        self.lines, self.states, self.reasons = [], [], []

    def p(self, s=""):
        self.lines.append(s)

    def gate(self, name, state, why=""):
        self.states.append(state)
        if state != PASS:
            self.reasons.append(f"[{name}] {state}: {why}")


def cap(acc, q):
    return acc["caps"][q if q in ("heat", "peak_T", "flame_mm") else "fields"]


def accuracy(card, spec, variant, data, name, mesh, against=None):
    """The bar of ADR-0010 section 3; with `against`, the refinement rule of section 8 instead: no worse than those errors plus u.
    The entries of the spec's list not_scored are printed in full against the bar and not gated; the refinement rule still holds for them."""
    acc = spec["accuracy"]
    skip = {(x["time_s"], x["quantity"]): x["reason"] for x in acc["not_scored"] if x["variant"] == variant and against is None}
    want = acc["fields"][variant] + ["heat", "peak_T", "flame_mm"]
    for t in [f"{x:g}" for x in acc["reported_times_s"] + acc["gated_times_s"]]:
        gated = float(t) in acc["gated_times_s"]
        o = data["times"].get(t, {})
        runs = o.get("runs", {})
        card.p(f"  t = {t} s" + ("" if gated else f"   not gated, {acc['reported_reason']}"))
        if "ours" not in runs or (against is None and "openfoam" not in runs):
            card.p("    missing")
            if gated:
                card.gate(name, INC, f"t {t}: a run or the reference is missing")
            continue
        if o["mesh"]["ours"] != mesh:
            card.gate(name, FAIL, f"t {t}: our run is on {o['mesh']['ours']}, the spec wants {mesh}")
        if o.get("asymmetry_K"):
            card.p("    reference runs, largest difference of T between the two halves [K], not gated: " + ", ".join(f"{n} {x:.1g}" for n, x in o["asymmetry_K"].items()))
        for q, x in o.get("step_not_falling", {}).items():
            card.p(f"    {q}: the reference's change does not fall when its step is halved ({', '.join(f'{c:.1e}' for c in x['changes'])}); the whole change {x['whole']:.1e} counts in u")
        if variant == "gri" and gated and float(t) > 0.1:       # u has two step parts there, and the start must have faded before a later time is scored (orch, 2026-12-29)
            x = o.get("start")
            if not x:
                card.gate(name, INC, f"t {t}: u lacks what is left of the start")
            else:
                card.p(f"    in u, what is left of the start at {x['at']} s: " + " ".join(f"{q} {v:.1e}" for q, v in x["change"].items()) + "; " + start_line(x))
                if x["not_faded"] and float(t) > float(x["at"]):
                    card.gate(name, INC, f"t {t}: " + start_line(x))
        bad = []
        for q in want:
            e, u = runs["ours"].get(q), (o.get("u") or {}).get(q)
            of = runs.get("openfoam", {}).get(q)
            b = cap(acc, q)
            if e is None or u is None:
                s, note = INC, "no error or no uncertainty"
            elif against is not None:
                base = against["times"].get(t, {}).get("runs", {}).get("ours", {}).get(q)
                s, note = (INC, "no error on the scored mesh") if base is None else (PASS if e <= base + u else FAIL, f"scored mesh {base:.2e} + u {u:.1e}" if base is not None else "")
            elif of is None:
                s, note = INC, "no OpenFOAM error"
            elif u > acc["max_uncertainty_over_cap"].get(t, 0.25) * b or u > acc["max_uncertainty_over_openfoam"] * of:
                s, note = INC, f"reference too uncertain: u {u:.1e}, may be {acc['max_uncertainty_over_cap'].get(t, 0.25):g} of the cap {b:g}, OpenFOAM {of:.1e}"
            else:
                s, note = (PASS if e + u <= min(of, b) else FAIL), f"u {u:.1e}, OpenFOAM {of:.1e}, cap {b:g}"
            shown = skip.get((float(t), q)) if None not in (e, u, of) else None      # what is missing cannot be shown, so it still counts
            if gated and not shown:
                card.gate(name, s, f"t {t} {q}: ours {e if e is None else format(e, '.2e')}; {note}")
            if shown:
                s = f"ours + u {e + u:.1e}, bar {min(of, b):.2g}: {shown}"
            bad.append((q, e, u, of, s if gated else "no reference"))
        if variant == "gri" and against is None:       # reported, not gated: the species that no gate sees (orch, 2026-12-28)
            for run, label in (("ours", "ours"), ("openfoam", "OpenFOAM"), ("openfoam-scored", "OpenFOAM on the scored mesh")):
                x = o.get("species", {}).get(run)
                if x or run != "openfoam-scored":
                    card.p(f"    all species, not gated, {label}: " + (species_line(x) if x else "NOT MEASURED"))
        for q, e, u, of, s in bad:
            f = lambda x: "      -" if x is None else f"{x:.1e}"
            timed = runs.get("openfoam-scored", {}).get(q)
            card.p(f"    {q:9s} ours {f(e)}  u {f(u)}  OpenFOAM {f(of)}" + (f" (on the scored mesh {f(timed)})" if timed is not None else "") + f"  cap {cap(acc, q):<6g} {s}")


def settings(card, name, base, other, may_change, must=None):
    """Nothing but `may_change` differs from the scored run."""
    a, b = base.get("settings"), other.get("settings")
    if not a or not b:
        return card.gate(name, INC, "settings missing")
    moved = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k) and k not in may_change)
    card.gate(name, FAIL if moved else PASS, "settings differ from the scored run: " + ", ".join(moved))
    for k, v in (must or {}).items():
        card.gate(name, PASS if float(b.get(k, "nan")) == v else FAIL, f"{k} is {b.get(k)}, the spec wants {v}")
    card.p(f"  {name}: settings {'differ: ' + ', '.join(moved) if moved else 'as frozen'}")


def solver_of(p, spec, man):
    """Is the timed solver the tested one (ours), or OpenFOAM as shipped? Returns what is wrong."""
    # With its output off, OpenFOAM does not shorten its last step: it stops at the step nearest to 0.5 s, up to half a step before or after it (Time::run)
    past = (p.get("end_time_s") or 0) - spec["end_time_s"]
    why = [] if abs(past) <= (1e-3 * spec["end_time_s"] if p["code"] == "openfoam" else 0) else [f"ran to {p.get('end_time_s')} s, not {spec['end_time_s']}"]
    if p["code"] == "ours":
        want, got = man.get("ours", {}).get("main", {}).get("settings"), p.get("settings")
        frozen = man.get("frozen", {}).get("commit")
        if not frozen or p.get("commit") != frozen:
            why.append(f"commit {p.get('commit')} is not the frozen one")
        if not want or not got:
            return why + ["settings missing"]
        free = spec["timed_run_may_differ"] + (list(REUSE) if p["variant"] == "no-reuse" else [])
        why += [f"{k} is {got.get(k)}, the scored run has {want.get(k)}" for k in sorted(want.keys() | got.keys()) if want.get(k) != got.get(k) and k not in free]
        if p["variant"] == "no-reuse":
            why += [f"{k} is not 0" for k in REUSE if float(got.get(k, "nan")) != 0]
    else:
        if p.get("version") != "v2606":
            why.append(f"OpenFOAM {p.get('version')}, not v2606")
        if "changes" not in p:
            why.append("the list of changed entries is missing")
        why += [f"changed {c}" for c in p.get("changes", []) if not any(c == a or c.startswith(a + ":") for a in spec["openfoam_may_change"])]
    return why


def point(perf, p):
    """One measured point's median, after checking repeats, spread and conditions."""
    s, c = p["seconds"], p.get("conditions", {})
    med = statistics.median(s)
    long = med > perf["long_run_s"]
    need, limit = (perf["min_repeats_long"], perf["max_spread_pct_long"]) if long else (perf["min_repeats"], perf["max_spread_pct"])
    spread = 100 * (max(s) - min(s)) / med
    why = []
    if len(s) < need:
        why.append(f"{len(s)} repeats, need {need}")
    if spread > limit:
        why.append(f"spread {spread:.1f} % > {limit:g} %")
    why += [f"{k} is {c.get(k)}, need {v}" for k, v in perf["conditions"].items() if c.get(k) != v]
    load = c.get("load_before") or [1e9]
    if max(load) >= perf["max_load_before"]:
        why.append(f"load {max(load):g} before a run")
    return med, spread, why


def performance(card, spec, man, data, keeps, ranks=None):
    variant = man["variant"]
    perf, v = spec["performance"], spec["variants"][variant]
    card.p(f"  machine {data.get('machine', '?')}")
    best = {}
    for code, kind, gated in [("openfoam", v["baseline"], True), ("ours", "headline", True), ("ours", "no-reuse", keeps)]:
        for n in ranks or perf["ranks"]:
            pts = [p for p in data["points"] if (p["code"], p["variant"], p["mesh"], p["ranks"]) == (code, kind, v["headline_mesh"], n)]
            if not pts:
                if gated:
                    card.gate("performance", INC, f"{code} {kind} on {n} ranks is not measured")
                continue
            for r in pts[0].get("discarded", []):
                card.p(f"    {code:9s} {kind:14s} {n} ranks: does not count: {r['seconds']:.2f} s, started {r['started']}: {r['why']}")
            if not pts[0]["seconds"]:
                card.gate("performance", INC, f"{code} {kind} on {n} ranks: no run counts")
                continue
            med, spread, why = point(perf, pts[0])
            why += solver_of(pts[0], spec, man)
            if len(pts) > 1:
                why.append(f"{len(pts)} points for the same case: put every repeat in one")
            card.gate("performance", FAIL if why else PASS, f"{code} {kind} on {n} ranks: " + "; ".join(why))
            card.p(f"    {code:9s} {kind:14s} {n} ranks: median {med:10.2f} s, spread {spread:4.1f} %, {len(pts[0]['seconds'])} repeats {'; '.join(why)}")
            hot = pts[0].get("conditions", {}).get("throttled_ms") or [None] * len(pts[0]["seconds"])
            card.p("      " + ", ".join(f"{x:.2f} s ({'throttling not known' if h is None else f'throttled {h} ms'})" for x, h in zip(pts[0]["seconds"], hot)))
            if med < best.get((code, kind), (1e99, 0))[0]:
                best[code, kind] = (med, n)
    for p in data["points"]:
        if p["variant"] not in (v["baseline"], "headline", "no-reuse") or p["mesh"] != v["headline_mesh"]:
            n = len(p["seconds"])
            card.p(f"    {p['code']:9s} {p['variant']:14s} {p['ranks']} ranks: " + (f"{'median' if n > 1 else 'single run'} {statistics.median(p['seconds']):10.2f} s" if n else "no run counts") + f" on {p['mesh']}  (reported only)")
    if v["baseline"] == "tutorial-tdac":
        card.p("    Light tuning of OpenFOAM with TDAC: without Treact, because TDAC never reads it (ADR-0010, section 4).")
    return best


def score(spec, man, base):
    card = Card()
    load = lambda p: json.loads((base / p).read_text()) if p else None
    variant = man["variant"]
    v, acc, ours = spec["variants"][variant], {k: load(p) for k, p in man.get("accuracy", {}).items()}, man.get("ours", {})
    card.p(f"counterflow2d scorecard, {variant}, headline mesh {v['headline_mesh']} (ADR-0010, spec version {spec['spec_version']})")
    for part, title, mesh in (("main", "Accuracy on the scored mesh", v["headline_mesh"]), ("holdout", "Hold-out: inlets at 0.2 m/s", v["holdout_mesh"]), ("finer", "Refinement", v["finer_mesh"])):
        card.p(f"\n== {title} ({mesh}) ==")
        if not acc.get(part) or (part == "finer" and not acc.get("main")):
            card.p("  missing"); card.gate(part, INC, "no accuracy.json"); continue
        accuracy(card, spec, variant, acc[part], part, mesh, acc["main"] if part == "finer" else None)
    card.p("\n  Note: at 0.1 s runs that differ slightly at the start still differ by 1e-3 to 1e-2 in T (record o025-mass-feedback, one reaction on 400x160).")
    card.p("\n== Fixed rules and mass ==")
    main = ours.get("main", {})
    for part, may, must in (("holdout", spec["holdout_may_change"], spec["holdout_settings"]), ("finer", spec["refinement_may_change"], None)):
        settings(card, part, main, ours.get(part, {}), may, must)
    frozen = man.get("frozen", {})
    same = {r.get("commit") for r in ours.values()} == {frozen.get("commit")} and frozen.get("commit") and frozen.get("log")
    card.gate("frozen", PASS if same and len(ours) == 3 else FAIL, "all three runs must use the frozen commit, named in a DECISION: log line")
    runs = frozen.get("runs", [])
    for part in ("main", "holdout", "finer"):
        n = sum(r.get("part") == part and not r.get("void") for r in runs)
        card.gate("frozen", PASS if n == 1 else FAIL, f"{part}: {n} accuracy runs count; the first one after the freeze is the only one that may")
    card.p("  every accuracy run since the freeze, in order:")
    for r in runs:
        card.p(f"    {r.get('part')}: {r.get('name')}" + (f"   void: {r['void']}" if r.get("void") else ""))
    m, f = main.get("max_mass_error"), ours.get("finer", {}).get("max_mass_error")
    card.gate("mass", INC if m is None or f is None else PASS if m < spec["max_mass_error"] and f < m else FAIL, f"largest mass error {m} (limit {spec['max_mass_error']}), {f} on the finer mesh")
    card.p(f"  largest mass error {m}, on the finer mesh {f}; limit {spec['max_mass_error']}. Hold-out: {ours.get('holdout', {}).get('max_mass_error')} (reported)")
    el = main.get("max_element_error") or {}
    lost = [e for e in spec["elements"] if e not in el]
    over = [e for e in spec["elements"] if e in el and not el[e] < spec["max_element_error"]]
    card.gate("elements", FAIL if over else INC if lost else PASS, f"over the limit {spec['max_element_error']}: {', '.join(over)}" if over else f"no total for {', '.join(lost)}")
    card.p(f"  largest error of an element's total, limit {spec['max_element_error']}: " + "  ".join(f"{e} {x:.1e}" for e, x in el.items()))
    kept = {k: float(main.get("settings", {}).get(k, 0)) for k in REUSE}
    keep = max(kept.values())
    if keep > 0:
        card.p("  chemistry is reused (" + ", ".join(f"{k} {x:g}" for k, x in kept.items()) + ")")
        for part in ("main", "holdout"):
            for t in [f"{x:g}" for x in spec["accuracy"]["gated_times_s"]]:
                r = ((acc.get(part) or {}).get("times", {}).get(t, {})).get("runs", {})
                a, b = r.get("ours"), r.get("ours-no-reuse")
                card.gate("keep_rate", PASS if a and b else INC, f"{part} t {t}: the errors without reuse are not measured")
                if a and b:
                    q = max(a, key=lambda q: abs(a[q] - b[q]) / cap(spec["accuracy"], q))
                    card.p(f"    {part} t {t}: reuse changes the errors by at most {abs(a[q] - b[q]):.1e} ({q})")
    card.p("\n== Time for the full 0.5 s ==")
    series, note = [], "NOT REPLICATED: 1 machine"
    if not man.get("perf"):
        card.p("  missing"); card.gate("performance", INC, "no perf.json")
    elif not man.get("perf_fallback"):
        series = [performance(card, spec, man, load(man["perf"]), keep > 0)]
    else:
        first, data = Card(), [load(p) for p in man["perf_fallback"]]
        performance(first, spec, man, load(man["perf"]), keep > 0)
        card.lines += first.lines + ["    not complete: " + r for r in first.reasons]
        card.gate("fallback", FAIL if all(s == PASS for s in first.states) else PASS, "the machine with all rank counts has a complete series, so that one counts")
        names = {load(man["perf"]).get("machine")} | {d.get("machine") for d in data}
        card.gate("fallback", PASS if len(data) == 2 and len(names) == 3 and None not in names else FAIL, "it needs two more machines, each named")
        ranks = spec["performance"]["fallback_ranks"]
        series = [performance(card, spec, man, d, keep > 0, ranks) for d in data]
        note = f"up to {max(ranks)} ranks; the lower of {len(data)} machines, because the series with {max(spec['performance']['ranks'])} ranks is incomplete"
    verdict = "CLAIMABLE" if all(s == PASS for s in card.states) else "NOT CLAIMABLE"
    pairs = [(b["openfoam", v["baseline"]], b["ours", "headline"], b.get(("ours", "no-reuse"))) for b in series if ("openfoam", v["baseline"]) in b and ("ours", "headline") in b]
    card.p("\n== Result ==")
    if pairs:
        of, us, plain = min(pairs, key=lambda x: x[0][0] / x[1][0])
        card.p(f"  {of[0] / us[0]:.1f} times faster than OpenFOAM v2606 as shipped, each at its best rank count ({of[1]} and {us[1]}), on the same mesh. {verdict} [{note}]")
        if plain:
            card.p(f"  without reusing chemistry: {of[0] / plain[0]:.1f} times")
        card.p("  OpenFOAM as shipped does not meet this accuracy bar; its errors are listed above. Faster chemistry add-ons for OpenFOAM exist and were not compared.")
    card.p(f"  {verdict}")
    for r in card.reasons:
        card.p("  - " + r)
    return verdict, card


def self_test():
    spec = json.loads((ROOT / "bench/eval/counterflow2d.json").read_text())
    names = spec["accuracy"]["fields"]["gri"] + ["heat", "peak_T", "flame_mm"]
    times = [f"{x:g}" for x in spec["accuracy"]["reported_times_s"] + spec["accuracy"]["gated_times_s"]]

    def acc(mesh, ours, of=0.02, u=1e-3):
        runs = {n: {q: x for q in names} for n, x in (("ours", ours), ("openfoam", of), ("ours-no-reuse", ours))}
        start = {"pair": ["a", "b"], "at": "0.2", "change": {q: 1e-4 for q in names}, "not_faded": []}
        return {"times": {t: {"u": {q: u for q in names}, "runs": copy.deepcopy(runs), "mesh": {n: mesh for n in runs}, "start": copy.deepcopy(start)} for t in times}}
    good = {"aslr_off": True, "pre_burn_s": 60, "output_off": True, "load_before": [0.2]}
    keys = {"keep_rate": "1", "fuel_velocity": "0.1", "air_velocity": "0.1", "nx": "200"}

    def pt(code, kind, n, s):
        p = {"code": code, "variant": kind, "mesh": "200x80", "ranks": n, "end_time_s": 0.5, "seconds": s, "conditions": dict(good)}
        return {**p, "commit": "c", "settings": {**keys, "px": str(n), **(dict.fromkeys(REUSE, "0") if kind == "no-reuse" else {})}} if code == "ours" else \
               {**p, "version": "v2606", "changes": ["system/blockMeshDict", "system/controlDict:writeInterval"]}
    files = {"m": acc("200x80", 1e-3), "h": acc("100x40", 2e-3), "f": acc("400x160", 5e-4),
             "p": {"machine": "x", "points": [pt(c, k, n, [s / n] * 5) for c, k, s in (("openfoam", "tutorial-tdac", 1000.), ("ours", "headline", 50.), ("ours", "no-reuse", 100.)) for n in (1, 2, 4, 8)]}}
    man = {"variant": "gri", "accuracy": {"main": "m", "holdout": "h", "finer": "f"}, "perf": "p", "frozen": {"commit": "c", "log": "DECISION: x", "runs": [{"part": k, "name": k} for k in ("main", "holdout", "finer")]},
           "ours": {"main": {"settings": keys, "commit": "c", "max_mass_error": 1e-3, "max_element_error": dict.fromkeys("CHON", 1e-3)}, "finer": {"settings": {**keys, "nx": "400"}, "commit": "c", "max_mass_error": 5e-4},
                    "holdout": {"settings": {**keys, "nx": "100", "fuel_velocity": "0.2", "air_velocity": "0.2"}, "commit": "c", "max_mass_error": 1e-3}}}

    def run(change=lambda f, m: None, card=False):
        f, m = copy.deepcopy(files), copy.deepcopy(man)
        change(f, m)
        with tempfile.TemporaryDirectory() as d:
            for n, x in f.items():
                (Path(d) / n).write_text(json.dumps(x))
            return score(spec, m, Path(d))[card]

    def field(f, t, q="CO2", part="m", **k):  # sets ours, openfoam, u of one quantity at one time
        for n, x in k.items():
            (f[part]["times"][t]["u"] if n == "u" else f[part]["times"][t]["runs"][n])[q] = x
    def timed(f, kind="headline", **k):       # the first timed point of that variant
        p = next(p for p in f["p"]["points"] if p["variant"] == kind)
        p.update(k)
        return p
    def fallback(f, m, short=True, ranks=(1, 2, 4), slower=2):   # perf loses its 8-rank points; machines y and z have up to 4 ranks, z with ours slower
        for name, k in (("y", 1), ("z", slower)):
            f[name] = {"machine": name, "points": [{**copy.deepcopy(q), "seconds": [x * (k if q["code"] == "ours" else 1) for x in q["seconds"]]} for q in f["p"]["points"] if q["ranks"] in ranks]}
        if short:
            f["p"]["points"] = [q for q in f["p"]["points"] if q["ranks"] < 8]
        m["perf_fallback"] = ["y", "z"]
    cases = [("all good", lambda f, m: None, True),
             ("fallback: 8 ranks incomplete, two machines complete", fallback, True),
             ("fallback although the series with 8 ranks is complete", lambda f, m: fallback(f, m, short=False), False),
             ("fallback with one machine only", lambda f, m: (fallback(f, m), m["perf_fallback"].pop()), False),
             ("fallback with the same machine twice", lambda f, m: (fallback(f, m), m.update(perf_fallback=["y", "y"])), False),
             ("fallback with one of the two incomplete", lambda f, m: (fallback(f, m), f["z"]["points"].pop()), False),
             ("8 ranks missing without the fallback", lambda f, m: (fallback(f, m), m.pop("perf_fallback")), False),
             ("an ungated time may be bad", lambda f, m: field(f, "0.05", ours=0.5), True),
             ("over the cap", lambda f, m: field(f, "0.3", ours=0.0095), False),
             ("worse than OpenFOAM", lambda f, m: field(f, "0.3", ours=0.004, openfoam=0.004), False),
             ("reference too uncertain", lambda f, m: field(f, "0.3", u=0.003), False),
             ("u just below b/2 at 0.1 s", lambda f, m: field(f, "0.1", u=0.0049), True),
             ("u just above b/2 at 0.1 s", lambda f, m: field(f, "0.1", u=0.0051), False),
             ("u above b/4 at 0.2 s", lambda f, m: field(f, "0.2", u=0.0026), False),
             ("u just below b/2 at 0.1 s, but ours plus u over the cap", lambda f, m: field(f, "0.1", u=0.0049, ours=0.0052), False),
             ("GRI, OH at 0.1 s: far off, but not scored", lambda f, m: field(f, "0.1", "OH", ours=0.5), True),
             ("GRI, CO at 0.1 s: reference too uncertain, but not scored", lambda f, m: field(f, "0.1", "CO", u=0.0072), True),
             ("GRI, OH at 0.1 s in the hold-out: not scored", lambda f, m: field(f, "0.1", "OH", "h", ours=0.5), True),
             ("GRI, OH at 0.2 s: scored", lambda f, m: field(f, "0.2", "OH", ours=0.5), False),
             ("GRI, OH at 0.2 s: u above b/4", lambda f, m: field(f, "0.2", "OH", u=0.0026), False),
             ("GRI, CO2 at 0.1 s: scored", lambda f, m: field(f, "0.1", "CO2", ours=0.5), False),
             ("GRI, CO2 at 0.1 s in the hold-out: u above b/2", lambda f, m: field(f, "0.1", "CO2", "h", u=0.0051), False),
             ("GRI, OH at 0.1 s: worse on the finer mesh", lambda f, m: field(f, "0.1", "OH", "f", ours=0.0021), False),
             ("a quantity missing", lambda f, m: f["m"]["times"]["0.1"]["runs"]["ours"].pop("OH"), False),
             ("a gated time missing", lambda f, m: f["h"]["times"].pop("0.5"), False),
             ("wrong mesh", lambda f, m: f["m"]["times"]["0.2"]["mesh"].update(ours="100x40"), False),
             ("worse on the finer mesh", lambda f, m: f["f"]["times"]["0.2"]["runs"]["ours"].update(T=0.0021), False),
             ("a tolerance retuned for the hold-out", lambda f, m: m["ours"]["holdout"]["settings"].update(chem_rel="1e-5"), False),
             ("the hold-out run at the old velocity", lambda f, m: m["ours"]["holdout"]["settings"].update(fuel_velocity="0.1"), False),
             ("another commit", lambda f, m: m["ours"]["finer"].update(commit="d"), False),
             ("an element's total over the limit", lambda f, m: m["ours"]["main"]["max_element_error"].update(N=2.1e-3), False),
             ("an element's total not measured", lambda f, m: m["ours"]["main"]["max_element_error"].pop("O"), False),
             ("the timed run without measuring the elements", lambda f, m: [p["settings"].update(elements="0") for p in f["p"]["points"] if p["code"] == "ours"], True),
             ("mass error over the limit", lambda f, m: m["ours"]["main"].update(max_mass_error=2.1e-3), False),
             ("reuse not disclosed", lambda f, m: f["m"]["times"]["0.5"]["runs"].pop("ours-no-reuse"), False),
             ("time without reuse missing", lambda f, m: f["p"].update(points=[p for p in f["p"]["points"] if p["variant"] != "no-reuse"]), False),
             ("a rank count missing", lambda f, m: f["p"]["points"].pop(0), False),
             ("no run of a point counts", lambda f, m: timed(f, seconds=[], discarded=[{"seconds": 1.0, "started": "", "why": "x"}]), False),
             ("too few repeats", lambda f, m: f["p"]["points"][0]["seconds"].pop(), False),
             ("noisy", lambda f, m: f["p"]["points"][0]["seconds"].append(1100.), False),
             ("busy machine", lambda f, m: f["p"]["points"][0]["conditions"].update(load_before=[3.0]), False),
             ("three repeats of a long run", lambda f, m: [p.update(seconds=[5000.] * 3) for p in f["p"]["points"] if p["code"] == "openfoam"], True),
             ("another build was timed", lambda f, m: timed(f, commit="d"), False),
             ("a looser tolerance was timed", lambda f, m: timed(f)["settings"].update(chem_rel="1e-2"), False),
             ("the point without reuse still reuses", lambda f, m: timed(f, "no-reuse")["settings"].update(keep_rate="1"), False),
             ("a run that stopped early", lambda f, m: timed(f, end_time_s=0.4), False),
             ("OpenFOAM's last step ends just past 0.5 s", lambda f, m: timed(f, "tutorial-tdac", end_time_s=0.50008), True),
             ("OpenFOAM's last step ends just before 0.5 s", lambda f, m: timed(f, "tutorial-tdac", end_time_s=0.49993), True),
             ("OpenFOAM stops 1 ms early", lambda f, m: timed(f, "tutorial-tdac", end_time_s=0.499), False),
             ("ours ends just before 0.5 s", lambda f, m: timed(f, end_time_s=0.49993), False),
             ("OpenFOAM ran on to 0.6 s", lambda f, m: timed(f, "tutorial-tdac", end_time_s=0.6), False),
             ("a run without its end time", lambda f, m: timed(f).pop("end_time_s"), False),
             ("the same point twice", lambda f, m: f["p"]["points"].append(copy.deepcopy(f["p"]["points"][0])), False),
             ("OpenFOAM not as shipped", lambda f, m: timed(f, "tutorial-tdac")["changes"].append("system/controlDict:maxCo"), False),
             ("OpenFOAM's changes not listed", lambda f, m: timed(f, "tutorial-tdac").pop("changes"), False),
             ("another OpenFOAM version", lambda f, m: timed(f, "tutorial-tdac", version="v2512"), False),
             ("a crashed run repeated, with the reason", lambda f, m: m["frozen"]["runs"].insert(0, {"part": "main", "name": "main-0", "void": "crash"}), True),
             ("a run repeated without a reason", lambda f, m: m["frozen"]["runs"].append({"part": "main", "name": "main-2"}), False),
             ("the runs since the freeze not listed", lambda f, m: m["frozen"].pop("runs"), False),
             ("u without what is left of the start", lambda f, m: f["m"]["times"]["0.3"].pop("start"), False),
             ("the start has not faded, seen at a later time", lambda f, m: f["m"]["times"]["0.3"]["start"].update(not_faded=["OH"]), False),
             ("the start has not faded, at the time of the pair itself", lambda f, m: f["m"]["times"]["0.2"]["start"].update(not_faded=["OH"]), True),
             ("a pair with one time only, as in the hold-out", lambda f, m: [f["h"]["times"][t]["start"].update(at="0.1", not_faded=None) for t in ("0.2", "0.3", "0.5")], True),
             ("no hold-out", lambda f, m: m["accuracy"].pop("holdout"), False)]
    bad = [n for n, change, ok in cases if (run(change) == "CLAIMABLE") != ok]
    steps = [("the change falls with the step", ([4e-4, 2e-4], 6e-4), (2e-4, True)), ("it grows", ([8e-4, 1.2e-3], 2e-3), (2e-3, False)),
             ("it turns back", ([1e-4, 3e-4], 2e-4), (3e-4, False)), ("it falls, then stays", ([4e-4, 2e-4, 2e-4], 8e-4), (8e-4, False)), ("two runs only", ([3e-4], 3e-4), (3e-4, True))]
    bad += [n for n, given, right in steps if step_part(*given) != right]
    cases += steps
    fades = [("the start got smaller", (1e-3, 2e-3, 2.5e-3), []), ("it grew, but is tiny", (2e-4, 1e-4, 2.5e-3), []), ("it grew", (3e-4, 1e-4, 2.5e-3), ["T"]), ("it stayed", (3e-4, 3e-4, 2.5e-3), ["T"])]
    bad += [n for n, given, right in fades if not_faded(*({"T": x} for x in given)) != right]
    cases += fades
    said = [l for l in run(fallback, card=True).lines if "times faster" in l]
    void = {"seconds": 41.5, "started": "2026-12-31T10:00Z", "why": "others used 0.30 threads on package 0 (limit 0.2)"}
    out = run(lambda f, m: timed(f).update(discarded=[void]), card=True)
    heat = run(lambda f, m: timed(f)["conditions"].update(throttled_ms=[0, 3, 0, 0, 0]), card=True)
    more = run(lambda f, m: f["p"]["points"].extend([{**copy.deepcopy(timed(f, "tutorial-tdac")), "variant": k, "seconds": x} for k, x in (("plain", [900.]), ("gamg", []), ("native", [3., 4., 5.]))]), card=True)
    lower = [("the throttle time is printed next to each run", any("50.00 s (throttled 0 ms), 50.00 s (throttled 3 ms)" in l for l in heat.lines), True),
             ("a run that does not count is printed and changes nothing", (any("does not count: 41.50 s, started 2026-12-31T10:00Z: others used 0.30" in l for l in out.lines), out.reasons), (True, [])),
             ("tuned and plain runs are printed, a single one is marked, and none of them counts", ([l.split("ranks: ")[1].split(" on ")[0].split() for l in more.lines if "(reported only)" in l], more.reasons),
              ([["single", "run", "900.00", "s"], ["no", "run", "counts"], ["median", "4.00", "s"]], [])),
             ("GRI: the scorecard says why Treact is missing", any("TDAC never reads it" in l for l in more.lines), True),
             ("fallback: the lower speed-up is the result, and it says so", (len(said), said[0].strip().startswith("10.0 times"), "up to 4 ranks; the lower of 2 machines" in said[0]), (1, True, True))]
    bad += [f"{n}: {got}" for n, got, right in lower if got != right]
    cases += lower
    far = acc("200x80", 1e-3)                  # OH far off at 0.1 s
    far["times"]["0.1"]["runs"]["ours"]["OH"] = 0.5
    both = copy.deepcopy(spec)
    both["accuracy"]["fields"]["one-reaction"].append("OH")
    shown, other = Card(), Card()
    accuracy(shown, spec, "gri", far, "main", "200x80")
    accuracy(other, both, "one-reaction", far, "main", "200x80")
    row = next(l for l in shown.lines if l.startswith("    OH") and "not scored" in l)
    listed = [("OH at 0.1 s is printed in full", all(x in row for x in ("ours 5.0e-01", "u 1.0e-03", "OpenFOAM 2.0e-02", "ours + u 5.0e-01", "bar 0.01", "reference too uncertain, not scored (Aniruddh, 2026-12-29)")), True),
              ("the list for GRI does not reach one reaction", other.states.count(FAIL), 1),
              ("the list has two entries", sorted((x["variant"], x["time_s"], x["quantity"]) for x in spec["accuracy"]["not_scored"]), [("gri", 0.1, "CO"), ("gri", 0.1, "OH")])]
    bad += [f"{n}: {got}" for n, got, right in listed if got != right]
    cases += listed
    with tempfile.TemporaryDirectory() as d:   # the count over all species, on two small runs
        def write(run, **fields):
            for n, (dim, v) in fields.items():
                f = Path(d) / run / "0.1" / n
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(("" if dim is None else f"class volScalarField;\ndimensions [{dim}];\n") + "internalField nonuniform List<scalar>\n4000\n(\n" + "\n".join(f"{x:.12g}" for x in v) + "\n)\n;\n")   # our solver writes no dimensions
            (Path(d) / run / "system").mkdir(exist_ok=True)
            (Path(d) / run / "system/blockMeshDict").write_text("(100 40 1)")
        ramp, one = [i / 3999 for i in range(4000)], "0 0 0 0 0 0 0"
        a, b, c, flat = [0.1 * x for x in ramp], [0.2 * x for x in ramp], [1e-9 * x for x in ramp], [0.3] * 4000
        inert = [1 - sum(x) for x in zip(a, b, c, flat)]
        write("ref", A=(one, a), B=(one, b), C=(one, c), AR=(one, flat), N2=(one, inert), T=("0 0 0 1 0 0 0", ramp))
        write("run", A=(None, a), B=(None, [x + 0.004 for x in b]), C=(None, [1.5 * x for x in c]), AR=(None, flat), T=(None, ramp))
        write("less", A=(one, a), B=(one, b), AR=(one, flat), T=("0 0 0 1 0 0 0", ramp))
        x, y = species(Path(d) / "run", Path(d) / "ref", "0.1"), species(Path(d) / "less", Path(d) / "ref", "0.1")
    counts = [("species: errors of 2 %, 29 % and, in the inert, 1.3 % of the range", (x["over_1pct"], x["over_10pct"], x["of"], x["absent"]), (3, 1, 4, [])),
              ("species: the inert carries the others' error", round(x["errors"]["N2"], 4), 0.0133),
              ("species: two fields a run does not write are named", y["absent"], ["C", "N2"]),
              ("asymmetry: 3 K between a cell and its mirror image", asymmetry([300.0, 400, 500, 600, 503, 600, 300, 400], (2, 4)), 3.0)]
    bad += [f"{n}: {got}" for n, got, right in counts if got != right]
    cases += counts
    print(f"self-test: {len(cases) - len(bad)} of {len(cases)} cases right" + "".join(f"\n  wrong: {n}" for n in bad))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--spec", type=Path, default=ROOT / "bench/eval/counterflow2d.json")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not a.manifest:
        ap.error("--manifest or --self-test")
    verdict, card = score(json.loads(a.spec.read_text()), json.loads(a.manifest.read_text()), a.manifest.resolve().parent)
    print("\n".join(card.lines))
    return 0 if verdict == "CLAIMABLE" else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Scorecard for counterflow2d (ADR-0010): says whether a speed-up is CLAIMABLE, and why not. Standard library only.

  python3 bench/score_counterflow2d.py --manifest FILE [--spec bench/eval/counterflow2d.json]      exit 0 only if CLAIMABLE
  python3 bench/score_counterflow2d.py --self-test

The manifest is JSON; paths are relative to it:
  variant    "one-reaction" or "gri"
  accuracy   {main, holdout, finer, tutorial-mesh, holdout-tutorial-mesh}: accuracy.json of cases/counterflow2d/accuracy.py. main and holdout hold the runs "ours" and "openfoam" (the
             baseline on the TUTORIAL mesh, which sets the bar), and may hold "openfoam-scored" (the timed run; printed). finer holds "ours" on the next finer mesh. With chemistry reused (keep_rate > 0), main and holdout also hold "ours-no-reuse"
             tutorial-mesh: our run at 0.1 m/s on the tutorial's mesh against the same reference as main. It gates nothing by its errors; the result says whether it meets the bar
             holdout-tutorial-mesh (gri): the same for the hold-out, against the same reference as holdout
  ours       {the same parts}: {settings: {key: value}, commit, max_mass_error, max_element_error: {C: ..., H: ..., O: ..., N: ...}} of our runs
  frozen     {commit, log, runs: [{part, name, void}]}: the frozen solver, the DECISION: log line that says so, and EVERY accuracy run made since, in
             order. part is one of those above; name is the folder of the run; void is why a run does not count (a crash, a wrong setting; never its result), else absent
  perf       perf.json: {machine, points: [{code: "ours" | "openfoam", variant, mesh, ranks, end_time_s, seconds: [...], conditions: {aslr_off,
             pre_burn_s, output_off, load_before: [...], throttled_ms: [...]}}]}. variant is the spec's baseline for openfoam, "headline" for ours, "no-reuse" for ours
             without reuse. The time of a point is OpenFOAM's median and our slowest run; our spread is shown and not gated. The baseline and "headline" are measured on the headline mesh and on the tutorial's mesh; any other variant is printed, not gated. Our points also have {commit, settings}, which must be the frozen commit and the
             scored run's settings. OpenFOAM's have {version, changes: ["system/controlDict:writeInterval", ...]}, every entry that is not as shipped
             discarded: [{seconds, started, why}] are the runs that don't count; all are printed
  perf_fallback   only if the series in perf, from the machine with all rank counts, stays incomplete: the perf.json files of the two machines with
             up to 4 ranks. Both must be complete; the lower speed-up is the result (ADR-0010, 6)
"""
import argparse, contextlib, copy, io, json, math, statistics, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cases/counterflow2d"))
from accuracy import asymmetry, first_line, late_line, not_faded, species, species_line, start_line, step_part
PASS, FAIL, INC = "PASS", "FAIL", "INCOMPLETE"
REUSE = ("keep_rate",)                        # 0: every cell integrated every step (keep_cold only acts on keep_rate)


class Card:
    def __init__(self):
        self.lines, self.states, self.reasons, self.scored = [], [], [], {}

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
    The spec's shown_times_s are printed in full against the bar and gate nothing."""
    acc = spec["accuracy"]
    want = acc["fields"][variant] + ["heat", "peak_T", "flame_mm"]
    for t in [f"{x:g}" for x in acc["reported_times_s"] + acc["shown_times_s"] + acc["gated_times_s"]]:
        gated, shown = float(t) in acc["gated_times_s"], float(t) in acc["shown_times_s"]
        o = data["times"].get(t, {})
        runs = o.get("runs", {})
        card.p(f"  t = {t} s" + ("" if gated else f"   {acc['shown_reason']}" if shown else f"   not gated, {acc['reported_reason']}"))
        if "ours" not in runs or (against is None and "openfoam" not in runs):
            card.p("    missing")
            if gated:
                card.gate(name, INC, f"t {t}: a run or the reference is missing")
            continue
        if o["mesh"]["ours"] != mesh:
            card.gate(name, FAIL, f"t {t}: our run is on {o['mesh']['ours']}, the spec wants {mesh}")
        bar = spec["variants"][variant]["tutorial_mesh"]
        if against is None and gated and o["mesh"].get("openfoam") != bar:
            card.gate(name, FAIL, f"t {t}: the bar comes from OpenFOAM on {o['mesh'].get('openfoam')}, it is the tutorial on {bar}")
        if gated:                                              # the run whose errors these are; it must be the one that counts (list of runs since the freeze)
            card.scored.setdefault(name, set()).add(o.get("folder", {}).get("ours"))
        for key, limit, what, show in (("asymmetry_K", acc["max_asymmetry_K"], "largest difference of T between the two halves [K]", "{:.2g}"),
                                       ("speed_change", acc["max_speed_change"], "change of the largest velocities to the finer step", "{:.2%}")):
            x = o.get(key)
            if x:
                card.p(f"    reference runs, {what}, limit {show.format(limit)}: " + ", ".join(f"{n} {show.format(v)}" for n, v in x.items()))
            if gated:
                over = [f"{n} {show.format(v)}" for n, v in (x or {}).items() if not v <= limit]
                card.gate(name, INC if over or not x else PASS, f"t {t}: reference runs, {what}: " + (f"over the limit {show.format(limit)}, both agents have to look first: {', '.join(over)}" if over else "not known"))
        for q, x in o.get("step_not_falling", {}).items():
            card.p(f"    {q}: the reference's change does not fall when its step is halved ({', '.join(f'{c:.1e}' for c in x['changes'])}); the whole change {x['whole']:.1e} counts in u")
        if variant == "gri" and gated:                          # u has two step parts there, and the start must have faded before a later time is scored (orch, 2026-12-29)
            x = o.get("start")
            if not x:
                card.gate(name, INC, f"t {t}: u lacks what is left of the start")
            else:
                card.p(f"    in u, what is left of the start at {x['at']} s: " + " ".join(f"{q} {v:.1e}" for q, v in x["change"].items()) + "; " + start_line(x))
                if x["not_faded"] and float(t) > float(x["at"]):
                    card.gate(name, INC, f"t {t}: " + start_line(x))
        if o.get("late"):
            card.p("    " + late_line(o["late"]))
            if gated:
                card.gate(name, INC if o["late"]["too_large"] else PASS, f"t {t}: " + late_line(o["late"]))
        x = o.get("first")                                     # OpenFOAM's first step is the same in all pairs behind u, so it needs runs of its own (orch, 2026-12-30)
        if x:
            card.p("    " + first_line(x))
        if gated:
            card.gate(name, PASS if x and (x["in_u"] or not x["large"]) else INC, f"t {t}: u lacks the effect of OpenFOAM's first time step")
        bad = []
        for q in want:
            e, u = runs["ours"].get(q), (o.get("u") or {}).get(q)
            of = runs.get("openfoam", {}).get(q)
            b = cap(acc, q)
            if e is None or u is None:
                s, note = INC, "no error or no uncertainty"
            elif against is not None:
                base = against["times"].get(t, {}).get("runs", {}).get("ours", {}).get(q)
                x = o.get("first") or {}                       # a larger u would allow more growth, so OpenFOAM's first step does not count here (ADR-0010, section 8)
                grow = u - (x["change"][q] if x.get("in_u") else 0)
                s, note = (INC, "no error on the scored mesh") if base is None else (PASS if e <= base + grow else FAIL, f"scored mesh {base:.2e} + u without OpenFOAM's first time step {grow:.1e}")
            elif of is None:
                s, note = INC, "no OpenFOAM error"
            elif u > acc["max_uncertainty_over_cap"].get(t, 0.25) * b or u > acc["max_uncertainty_over_openfoam"] * of:
                s, note = INC, f"reference too uncertain: u {u:.1e}, may be {acc['max_uncertainty_over_cap'].get(t, 0.25):g} of the cap {b:g}, OpenFOAM {of:.1e}"
            else:
                s, note = (PASS if e + u <= min(of, b) else FAIL), f"u {u:.1e}, OpenFOAM {of:.1e}, cap {b:g}"
            if gated:
                card.gate(name, s, f"t {t} {q}: ours {e if e is None else format(e, '.2e')}; {note}")
            if shown:
                s = "not gated" if None in (e, u, of) else f"ours + u {e + u:.1e}, bar {min(of, b):.2g}, not gated"
            bad.append((q, e, u, of, s if gated or shown else "no reference"))
        if variant == "gri" and against is None:       # reported, not gated: the species that no gate sees (orch, 2026-12-28)
            for run, label in (("ours", "ours"), ("openfoam", "OpenFOAM"), ("openfoam-scored", "OpenFOAM on the scored mesh")):
                x = o.get("species", {}).get(run)
                if x or run != "openfoam-scored":
                    card.p(f"    all species, not gated, {label}: " + (species_line(x) if x else "NOT MEASURED"))
        for q, e, u, of, s in bad:
            f = lambda x: "      -" if x is None else f"{x:.1e}"
            timed = runs.get("openfoam-scored", {}).get(q)
            card.p(f"    {q:9s} ours {f(e)}  u {f(u)}  OpenFOAM {f(of)}" + (f" (on the scored mesh {f(timed)})" if timed is not None else "") + f"  cap {cap(acc, q):<6g} {s}")


def parts_shown(v):
    """Our runs on the tutorial's mesh: (part, the part with the same reference, title, mesh). The hold-out has one if its scored run is on another mesh."""
    return ([("tutorial-mesh", "main", "Ours on the tutorial's mesh", v["tutorial_mesh"])]
            + ([("holdout-tutorial-mesh", "holdout", "Hold-out, ours on the tutorial's mesh", v["holdout_shown_mesh"])] if v.get("holdout_shown_mesh") else []))


def short(own, good="", end=""):
    """Whether a shown run meets the bar. Not known is not a miss."""
    return (f"meets the bar {good}".rstrip() if own.states and not own.reasons else
            f"{'does NOT meet' if FAIL in own.states else 'is INCOMPLETE against'} the bar ({len(own.reasons)} entries){end}")


def same_reference(card, spec, name, data, main, against="scored"):
    """The same reference, with the same uncertainty, as for the run that is scored."""
    for t in [f"{x:g}" for x in spec["accuracy"]["gated_times_s"]]:
        a, b = main["times"].get(t, {}), data["times"].get(t, {})
        other = [k for k in ("reference", "u") if not a.get(k) or a.get(k) != b.get(k)]
        card.gate(name, FAIL if other else PASS, f"t {t}: not measured against the {'hold-out' if against == 'holdout' else 'scored'} run's reference: {', '.join(other)} differ" + ("" if a.get("reference") else " or missing"))


def same_variant(card, name, data, variant):
    card.gate(name, PASS if data.get("variant") == variant else FAIL, f"accuracy.json is of {data.get('variant')}, not of {variant}")


def on_mesh(card, name, run, mesh):
    s = run.get("settings") or {}
    card.gate(name, PASS if f"{s.get('nx')}x{s.get('ny')}" == mesh else FAIL, f"our run's settings say {s.get('nx')}x{s.get('ny')}, the spec wants {mesh}")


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


def solver_of(p, spec, man, part="main"):
    """Is the timed solver the tested one (ours), or OpenFOAM as shipped? Returns what is wrong."""
    # With its output off, OpenFOAM does not shorten its last step: it stops at the step nearest to 0.5 s, up to half a step before or after it (Time::run)
    past = (p.get("end_time_s") or 0) - spec["end_time_s"]
    why = [] if abs(past) <= (1e-3 * spec["end_time_s"] if p["code"] == "openfoam" else 0) else [f"ran to {p.get('end_time_s')} s, not {spec['end_time_s']}"]
    if p["code"] == "ours":
        want, got = man.get("ours", {}).get(part, {}).get("settings"), p.get("settings")
        frozen = man.get("frozen", {}).get("commit")
        if not frozen or p.get("commit") != frozen:
            why.append(f"commit {p.get('commit')} is not the frozen one")
        if not want or not got:
            return why + ["settings missing"]
        if f"{got.get('nx')}x{got.get('ny')}" != p["mesh"]:
            why.append(f"its settings say {got.get('nx')}x{got.get('ny')}, not {p['mesh']}")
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
    """One measured point's time, after checking repeats, spread and conditions: OpenFOAM's median, or our slowest run, and our spread fails nothing (ADR-0010, section 7)."""
    s, c = p["seconds"], p.get("conditions", {})
    if not all(isinstance(x, (int, float)) and math.isfinite(x) and x > 0 for x in s):
        return 1e99, 0.0, [f"a time is not a positive number: {s}"]
    med = statistics.median(s)
    long = med > perf["long_run_s"]
    need, limit = (perf["min_repeats_long"], perf["max_spread_pct_long"]) if long else (perf["min_repeats"], perf["max_spread_pct"])
    spread = 100 * (max(s) - min(s)) / med
    why, slowest = [], p["code"] in perf["slowest_run_counts"]
    if len(s) < need:
        why.append(f"{len(s)} repeats, need {need}")
    if spread > limit and not slowest:
        why.append(f"spread {spread:.1f} % > {limit:g} %")
    why += [f"{k} is {c.get(k)}, need {v}" for k, v in perf["conditions"].items() if c.get(k) != v]
    load, hot = c.get("load_before") or [], c.get("throttled_ms") or []
    if len(load) != len(s) or len(hot) != len(s):
        why.append(f"{len(s)} runs, but {len(load)} values of the load before them and {len(hot)} of the throttling")
    if load and max(load) >= perf["max_load_before"]:
        why.append(f"load {max(load):g} before a run")
    for x, h in zip(s, hot):                                 # None: the machine does not say
        if h is not None and h / 1000 > perf["max_throttled_share"] * x:
            why.append(f"the processor throttled for {h / 10 / x:.2f} % of a run, limit {100 * perf['max_throttled_share']:g} %")
    return max(s) if slowest else med, spread, why


def performance(card, spec, man, data, keeps, ranks=None):
    variant = man["variant"]
    perf, v = spec["performance"], spec["variants"][variant]
    card.p(f"  machine {data.get('machine', '?')}")
    best, big, small = {}, v["headline_mesh"], v["tutorial_mesh"]
    wanted = [("openfoam", v["baseline"], big, True), ("ours", "headline", big, True), ("ours", "no-reuse", big, keeps), ("openfoam", v["baseline"], small, True), ("ours", "headline", small, True)]
    for code, kind, mesh, gated in wanted:
        for n in ranks or perf["ranks"]:
            pts = [p for p in data["points"] if (p["code"], p["variant"], p["mesh"], p["ranks"]) == (code, kind, mesh, n)]
            label = f"{code} {kind} on {mesh}, {n} ranks"
            if not pts:
                if gated:
                    card.gate("performance", INC, f"{label}: not measured")
                continue
            for r in pts[0].get("discarded", []):
                card.p(f"    {code:9s} {kind:14s} {mesh:7s} {n} ranks: does not count: {r['seconds']:.2f} s, started {r['started']}: {r['why']}")
            if not pts[0]["seconds"]:
                card.gate("performance", INC, f"{label}: no run counts")
                continue
            time, spread, why = point(perf, pts[0])
            slowest = code in perf["slowest_run_counts"]
            why += solver_of(pts[0], spec, man, "main" if mesh == big else "tutorial-mesh")
            if len(pts) > 1:
                why.append(f"{len(pts)} points for the same case: put every repeat in one")
            card.gate("performance", FAIL if why else PASS, f"{label}: " + "; ".join(why))
            card.p(f"    {code:9s} {kind:14s} {mesh:7s} {n} ranks: {'slowest run' if slowest else 'median'} {time:10.2f} s, spread {spread:4.1f} %{' (shown, not gated)' if slowest else ''}, {len(pts[0]['seconds'])} repeats {'; '.join(why)}")
            hot = pts[0].get("conditions", {}).get("throttled_ms") or [None] * len(pts[0]["seconds"])
            card.p("      " + ", ".join(f"{x:.2f} s ({'throttling not known' if h is None else f'throttled {h} ms'})" for x, h in zip(pts[0]["seconds"], hot)))
            if time < best.get((code, kind, mesh), (1e99, 0))[0]:
                best[code, kind, mesh] = (time, n)
    known = {code: {h is not None for p in data["points"] if p["code"] == code for h in p.get("conditions", {}).get("throttled_ms") or []} for code in ("openfoam", "ours")}
    if len(set().union(*known.values())) > 1:                # a throttled run of OpenFOAM nobody sees would make our speed-up larger (orch, 2026-12-30)
        card.gate("performance", INC, "throttling must be reported for every run of the series or for none: " + "; ".join(
            f"{code}: {'known for every run' if k == {True} else 'not known' if k == {False} else 'known for some runs only'}" for code, k in known.items()))
    for p in data["points"]:
        if (p["code"], p["variant"], p["mesh"]) not in [w[:3] for w in wanted]:
            n, slowest = len(p["seconds"]), p["code"] in perf["slowest_run_counts"]
            card.p(f"    {p['code']:9s} {p['variant']:14s} {p['ranks']} ranks: " + (f"{'single run' if n == 1 else 'slowest run' if slowest else 'median'} {(max if slowest else statistics.median)(p['seconds']):10.2f} s" if n else "no run counts") + f" on {p['mesh']}  (reported only)")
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
        on_mesh(card, part, ours.get(part, {}), mesh); same_variant(card, part, acc[part], variant)
        if part == "finer":
            same_reference(card, spec, part, acc[part], acc["main"])
    there = {}                                                 # runs on the tutorial's mesh, each with its own card: a miss there is said next to the result and does not decide the verdict
    for part, against, title, mesh in parts_shown(v):
        card.p(f"\n== {title} ({mesh}): not gated by its errors, printed with the result ==")
        there[part] = own = Card()
        if not acc.get(part) or not acc.get(against):
            card.p("  missing"); card.gate(part, INC, "no accuracy.json"); continue
        accuracy(own, spec, variant, acc[part], part, mesh)
        card.lines += own.lines; card.scored.update(own.scored)
        on_mesh(card, part, ours.get(part, {}), mesh); same_variant(card, part, acc[part], variant); same_reference(card, spec, part, acc[part], acc[against], against)
        card.p("  it " + short(own, "at every gated time", ":"))
        card.lines += ["    " + r for r in own.reasons]
    card.p("\n  Note: at 0.1 s runs that differ slightly at the start still differ by 1e-3 to 1e-2 in T (record o025-mass-feedback, one reaction on 400x160).")
    card.p("\n== Fixed rules and mass ==")
    main = ours.get("main", {})
    for k, x in spec["main_settings"].items():
        card.gate("main", PASS if float((main.get("settings") or {}).get(k, "nan")) == x else FAIL, f"{k} is {(main.get('settings') or {}).get(k)}, the spec wants {x}")
    for part, may, must in (("holdout", spec["holdout_may_change"], spec["holdout_settings"]), ("finer", spec["refinement_may_change"], None), ("tutorial-mesh", spec["refinement_may_change"], None),
                            *([("holdout-tutorial-mesh", spec["holdout_may_change"], spec["holdout_settings"])] if "holdout-tutorial-mesh" in there else [])):
        settings(card, part, main, ours.get(part, {}), may, must)
    frozen, wanted = man.get("frozen", {}), ["main", "holdout", "finer", *there]
    same = {r.get("commit") for r in ours.values()} == {frozen.get("commit")} and frozen.get("commit") and frozen.get("log")
    card.gate("frozen", PASS if same and set(ours) == set(wanted) else FAIL, f"all of our runs ({', '.join(wanted)}) must be there and use the frozen commit, named in a DECISION: log line")
    runs = frozen.get("runs", [])
    for part in wanted:
        counts = [r.get("name") for r in runs if r.get("part") == part and not r.get("void")]
        card.gate("frozen", PASS if len(counts) == 1 else FAIL, f"{part}: {len(counts)} accuracy runs count; the first one after the freeze is the only one that may")
        if part in card.scored:
            card.gate("frozen", PASS if card.scored[part] == set(counts) else FAIL, f"{part}: the errors come from {', '.join(sorted(map(str, card.scored[part])))}, the run that counts is {', '.join(map(str, counts))}")
    card.p("  every accuracy run since the freeze, in order:")
    for r in runs:
        card.p(f"    {r.get('part')}: {r.get('name')}" + (f"   void: {r['void']}" if r.get("void") else ""))
    m, f = main.get("max_mass_error"), ours.get("finer", {}).get("max_mass_error")
    card.gate("mass", INC if m is None or f is None else PASS if m < spec["max_mass_error"] and f < m else FAIL, f"largest mass error {m} (limit {spec['max_mass_error']}), {f} on the finer mesh")
    h = ours.get("holdout", {}).get("max_mass_error")
    card.gate("mass", INC if h is None else PASS if h < spec["max_mass_error"] else FAIL, f"largest mass error in the hold-out {h} (limit {spec['max_mass_error']})")
    card.p(f"  largest mass error {m}, on the finer mesh {f}, in the hold-out {h}; limit {spec['max_mass_error']}. On the tutorial's mesh, not gated: " + ", ".join(f"{k} {ours.get(k, {}).get('max_mass_error')}" for k in there))
    for part, name in (("main", ""), ("holdout", "hold-out: ")):
        el = ours.get(part, {}).get("max_element_error") or {}
        lost = [e for e in spec["elements"] if e not in el]
        over = [e for e in spec["elements"] if e in el and not el[e] < spec["max_element_error"]]
        card.gate("elements", FAIL if over else INC if lost else PASS, name + (f"over the limit {spec['max_element_error']}: {', '.join(over)}" if over else f"no total for {', '.join(lost)}"))
        card.p(f"  {name}largest error of an element's total, limit {spec['max_element_error']}: " + "  ".join(f"{e} {x:.1e}" for e, x in el.items()))
    unsaid = [k for k in REUSE if k not in (main.get("settings") or {})]
    card.gate("keep_rate", INC if unsaid else PASS, f"the scored run's settings do not say {', '.join(unsaid)}: whether chemistry is reused is not known")
    kept = {k: float((main.get("settings") or {}).get(k, 0)) for k in REUSE}
    keep = max(kept.values())
    if keep > 0:
        card.p("  chemistry is reused (" + ", ".join(f"{k} {x:g}" for k, x in kept.items()) + ")")
        for part in ("main", "holdout", *there):
            for t in [f"{x:g}" for x in spec["accuracy"]["gated_times_s"]]:
                r = ((acc.get(part) or {}).get("times", {}).get(t, {})).get("runs", {})
                a, b = r.get("ours"), r.get("ours-no-reuse")
                if part not in there:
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
    big, small, base_, us_ = v["headline_mesh"], v["tutorial_mesh"], ("openfoam", v["baseline"]), ("ours", "headline")
    card.p("\n== Result ==")
    # the headline, and directly under it the two others that ADR-0010 section 6 asks for. Each is the lowest of the machines.
    rows = [("HEADLINE, same mesh", (*base_, big), (*us_, big)), ("  without reusing chemistry", (*base_, big), ("ours", "no-reuse", big)),
            ("A, against the tutorial run that sets the bar", (*base_, small), (*us_, big)), ("B, both on the tutorial's mesh", (*base_, small), (*us_, small))]
    for title, x, y in rows:
        both = [(b[x], b[y]) for b in series if x in b and y in b]
        if both:
            of, us = min(both, key=lambda p: p[0][0] / p[1][0])
            card.p(f"  {title}: " + (f"{of[0] / us[0]:.1f} times faster than OpenFOAM v2606 as shipped, with the accuracy judged from {min(spec['accuracy']['gated_times_s']):g} s on" if verdict == "CLAIMABLE" else "no speed-up is quoted")
                   + f": OpenFOAM {x[2]} {of[0]:.1f} s on {of[1]} ranks, ours {y[2]} {us[0]:.1f} s on {us[1]}{' (slowest run)' if y[0] in spec['performance']['slowest_run_counts'] else ''}. {verdict} [{note}]")
            if title[0] == "B":
                card.p("    ours on this mesh " + short(there["tutorial-mesh"], end=", above"))
                if "holdout-tutorial-mesh" in there:
                    card.p("    and in the hold-out on this mesh it " + short(there["holdout-tutorial-mesh"], end=", above"))
    if series:
        card.p("  Each code at its best rank count. OpenFOAM as shipped does not meet this accuracy bar; its errors are listed above. Faster chemistry add-ons for OpenFOAM exist and were not compared.")
    card.p(f"  {verdict}")
    for r in card.reasons:
        card.p("  - " + r)
    return verdict, card


def self_test():
    spec = json.loads((ROOT / "bench/eval/counterflow2d.json").read_text())
    names = spec["accuracy"]["fields"]["gri"] + ["heat", "peak_T", "flame_mm"]
    times = [f"{x:g}" for k in ("reported", "shown", "gated") for x in spec["accuracy"][k + "_times_s"]]

    def acc(mesh, ours, folder="main", of=0.02, u=1e-3):
        runs = {n: {q: x for q in names} for n, x in (("ours", ours), ("openfoam", of), ("ours-no-reuse", ours))}
        start = {"pair": ["a", "b"], "at": "0.2", "change": {q: 1e-4 for q in names}, "not_faded": []}
        return {"variant": "gri", "times": {t: {"reference": "r", "u": {q: u for q in names}, "runs": copy.deepcopy(runs), "mesh": {n: "100x40" if n == "openfoam" else mesh for n in runs}, "folder": {"ours": folder},
                              "asymmetry_K": {"r": 0.2}, "speed_change": {"r against s": 0.01}, "start": copy.deepcopy(start), "first": {"pair": ["a", "b"], "at": t, "change": {q: 1e-4 for q in names}, "large": [], "in_u": False}} for t in times}}
    good = {"aslr_off": True, "pre_burn_s": 60, "output_off": True, "load_before": [0.2] * 5, "throttled_ms": [0] * 5}
    keys = {"keep_rate": "1", "fuel_velocity": "0.1", "air_velocity": "0.1", "nx": "200", "ny": "80"}

    def pt(code, kind, n, s, mesh="200x80"):
        p = {"code": code, "variant": kind, "mesh": mesh, "ranks": n, "end_time_s": 0.5, "seconds": s, "conditions": copy.deepcopy(good)}
        return {**p, "commit": "c", "settings": {**keys, "px": str(n), **dict(zip(("nx", "ny"), mesh.split("x"))), **(dict.fromkeys(REUSE, "0") if kind == "no-reuse" else {})}} if code == "ours" else \
               {**p, "version": "v2606", "changes": ["system/blockMeshDict", "system/controlDict:writeInterval"]}
    files = {"m": acc("200x80", 1e-3), "h": acc("200x80", 2e-3, "holdout"), "ht": acc("100x40", 4e-3, "holdout-tutorial-mesh"), "f": acc("400x160", 5e-4, "finer"), "t": acc("100x40", 3e-3, "tutorial-mesh"),
             "p": {"machine": "x", "points": [pt(c, k, n, [s / n] * 5) for c, k, s in (("openfoam", "tutorial-tdac", 1000.), ("ours", "headline", 50.), ("ours", "no-reuse", 100.)) for n in (1, 2, 4, 8)]
                                             + [pt(c, k, n, [s / n] * 5, "100x40") for c, k, s in (("openfoam", "tutorial-tdac", 150.), ("ours", "headline", 10.)) for n in (1, 2, 4, 8)]}}
    man = {"variant": "gri", "accuracy": {"main": "m", "holdout": "h", "finer": "f", "tutorial-mesh": "t", "holdout-tutorial-mesh": "ht"}, "perf": "p", "frozen": {"commit": "c", "log": "DECISION: x", "runs": [{"part": k, "name": k} for k in ("main", "holdout", "finer", "tutorial-mesh", "holdout-tutorial-mesh")]},
           "ours": {"main": {"settings": keys, "commit": "c", "max_mass_error": 1e-3, "max_element_error": dict.fromkeys("CHON", 1e-3)}, "finer": {"settings": {**keys, "nx": "400", "ny": "160"}, "commit": "c", "max_mass_error": 5e-4},
                    "tutorial-mesh": {"settings": {**keys, "nx": "100", "ny": "40"}, "commit": "c", "max_mass_error": 1e-3},
                    "holdout": {"settings": {**keys, "fuel_velocity": "0.2", "air_velocity": "0.2"}, "commit": "c", "max_mass_error": 1e-3, "max_element_error": dict.fromkeys("CHON", 1e-3)},
                    "holdout-tutorial-mesh": {"settings": {**keys, "nx": "100", "ny": "40", "fuel_velocity": "0.2", "air_velocity": "0.2"}, "commit": "c", "max_mass_error": 3e-3}}}

    def run(change=lambda f, m: None, card=False):
        f, m = copy.deepcopy(files), copy.deepcopy(man)
        change(f, m)
        with tempfile.TemporaryDirectory() as d:
            for n, x in f.items():
                (Path(d) / n).write_text(json.dumps(x))
            return score(spec, m, Path(d))[card]

    def field(f, t, q="CO2", part="m", **k):  # sets ours, openfoam, u of one quantity at one time
        for n, x in k.items():
            for x_ in ("m", "f", "t") if n == "u" and part == "m" else (part,):          # the three share one reference
                (f[x_]["times"][t]["u"] if n == "u" else f[x_]["times"][t]["runs"][n])[q] = x
    def timed(f, kind="headline", **k):       # the first timed point of that variant
        p = next(p for p in f["p"]["points"] if p["variant"] == kind)
        p.update(k)
        return p
    def spot(f, code, mesh, n):                 # OpenFOAM's point, or ours with the headline's settings
        return next(p for p in f["p"]["points"] if (p["code"], p["mesh"], p["ranks"]) == (code, mesh, n) and p["variant"] != "no-reuse")
    def fewer(p):
        p["seconds"].pop(); [p["conditions"][k].pop() for k in ("load_before", "throttled_ms")]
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
             ("0.1 s: far off, but only shown", lambda f, m: field(f, "0.1", ours=0.5), True),
             ("0.1 s: far off in the hold-out, but only shown", lambda f, m: field(f, "0.1", part="h", ours=0.5), True),
             ("0.1 s: worse on the finer mesh, but only shown", lambda f, m: field(f, "0.1", part="f", ours=0.5), True),
             ("0.1 s: reference too uncertain, lopsided and without the first step, but only shown", lambda f, m: (field(f, "0.1", u=0.5), f["m"]["times"]["0.1"]["asymmetry_K"].update(r=9.), f["m"]["times"]["0.1"].pop("first")), True),
             ("0.1 s: nothing there", lambda f, m: [f[k]["times"].pop("0.1") for k in ("m", "h", "ht", "f", "t")], True),
             ("u just below b/4 at 0.2 s", lambda f, m: field(f, "0.2", u=0.0024), True),
             ("u above b/4 at 0.2 s", lambda f, m: field(f, "0.2", u=0.0026), False),
             ("u just below b/4 at 0.2 s, but ours plus u over the cap", lambda f, m: field(f, "0.2", u=0.0024, ours=0.0077), False),
             ("GRI, OH at 0.2 s: scored", lambda f, m: field(f, "0.2", "OH", ours=0.5), False),
             ("GRI, OH at 0.2 s: u above b/4", lambda f, m: field(f, "0.2", "OH", u=0.0026), False),
             ("GRI, CO2 at 0.2 s in the hold-out: u above b/4", lambda f, m: field(f, "0.2", "CO2", "h", u=0.0026), False),
             ("GRI, OH at 0.2 s: worse on the finer mesh", lambda f, m: field(f, "0.2", "OH", "f", ours=0.0021), False),
             ("a quantity missing", lambda f, m: f["m"]["times"]["0.2"]["runs"]["ours"].pop("OH"), False),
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
             ("noisy: OpenFOAM", lambda f, m: spot(f, "openfoam", "200x80", 1)["seconds"].__setitem__(0, 1060.), False),
             ("noisy: OpenFOAM, within the limit", lambda f, m: spot(f, "openfoam", "200x80", 1)["seconds"].__setitem__(0, 1040.), True),
             ("noisy: OpenFOAM on the tutorial's mesh", lambda f, m: spot(f, "openfoam", "100x40", 8)["seconds"].__setitem__(0, 20.), False),
             ("noisy: a long run of OpenFOAM", lambda f, m: spot(f, "openfoam", "200x80", 1).update(seconds=[5000., 5000., 5000., 5000., 5200.]), False),
             ("noisy: the headline, whose slowest run counts", lambda f, m: spot(f, "ours", "200x80", 1)["seconds"].__setitem__(0, 57.), True),
             ("noisy: the headline on the tutorial's mesh", lambda f, m: spot(f, "ours", "100x40", 8)["seconds"].__setitem__(0, 1.4), True),
             ("noisy: ours without reuse", lambda f, m: timed(f, "no-reuse")["seconds"].__setitem__(0, 113.), True),
             ("the headline: four repeats", lambda f, m: fewer(spot(f, "ours", "200x80", 8)), False),
             ("the headline on the tutorial's mesh: four repeats", lambda f, m: fewer(spot(f, "ours", "100x40", 8)), False),
             ("the headline: throttled", lambda f, m: spot(f, "ours", "200x80", 8)["conditions"].update(throttled_ms=[0, 0, 0, 0, 20]), False),
             ("the headline on the tutorial's mesh: throttled", lambda f, m: spot(f, "ours", "100x40", 8)["conditions"].update(throttled_ms=[0, 0, 0, 0, 20]), False),
             ("the headline: a busy machine", lambda f, m: spot(f, "ours", "200x80", 8)["conditions"].update(load_before=[0.2] * 4 + [1.5]), False),
             ("ours without reuse: four repeats", lambda f, m: fewer(timed(f, "no-reuse")), False),
             ("ours without reuse: throttled", lambda f, m: timed(f, "no-reuse")["conditions"].update(throttled_ms=[0, 0, 0, 0, 200]), False),
             ("ours without reuse: a busy machine", lambda f, m: timed(f, "no-reuse")["conditions"].update(load_before=[0.2] * 4 + [1.5]), False),
             ("busy machine", lambda f, m: f["p"]["points"][0]["conditions"].update(load_before=[3.0]), False),
             ("three repeats of a long run", lambda f, m: [(p.update(seconds=[5000.] * 3), p["conditions"].update(load_before=[0.2] * 3, throttled_ms=[0] * 3)) for p in f["p"]["points"] if p["code"] == "openfoam"], True),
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
    # gaps found by apratim (O-032): each must fail, and for its own reason
    every = lambda f, part: f[part]["times"].values()
    gaps = [("the bar from OpenFOAM on the scored mesh", lambda f, m: f["m"]["times"]["0.2"]["mesh"].update(openfoam="200x80"), "the bar comes from OpenFOAM on 200x80"),
            ("the finer run against a very uncertain reference", lambda f, m: [(o["runs"]["ours"].update(T=0.5), o["u"].update(T=1.)) for o in every(f, "f")], "not measured against the scored run's reference: u differ"),
            ("the finer run against another reference", lambda f, m: [o.update(reference="q") for o in every(f, "f")], "reference differ"),
            ("everything at 0.3 m/s", lambda f, m: [x["settings"].update(fuel_velocity="0.3", air_velocity="0.3") for x in [m["ours"][k] for k in ("main", "finer", "tutorial-mesh")] + [p for p in f["p"]["points"] if p["code"] == "ours"]], "[main] FAIL: fuel_velocity is 0.3"),
            ("another mesh under the label of the scored one", lambda f, m: [x["settings"].update(nx="50") for x in [m["ours"]["main"]] + [p for p in f["p"]["points"] if p["code"] == "ours"]], "our run's settings say 50x80"),
            ("a timed run on another mesh than its label", lambda f, m: timed(f)["settings"].update(ny="40"), "its settings say 200x40, not 200x80"),
            ("the finer run on another mesh than its label", lambda f, m: m["ours"]["finer"]["settings"].update(nx="200"), "[finer] FAIL: our run's settings say 200x160"),
            ("the settings do not say whether chemistry is reused", lambda f, m: [x["settings"].pop("keep_rate") for x in list(m["ours"].values()) + [p for p in f["p"]["points"] if p["code"] == "ours"]], "do not say keep_rate"),
            ("a lopsided reference", lambda f, m: f["m"]["times"]["0.3"]["asymmetry_K"].update(r=50.), "over the limit 1, both agents have to look first: r 50"),
            ("a lopsided reference of the hold-out", lambda f, m: f["h"]["times"]["0.2"]["asymmetry_K"].update(r=1.1), "[holdout] INCOMPLETE: t 0.2: reference runs, largest difference of T"),
            ("the symmetry is not known", lambda f, m: f["m"]["times"]["0.3"].pop("asymmetry_K"), "halves [K]: not known"),
            ("false velocities in a reference run", lambda f, m: f["h"]["times"]["0.2"].update(speed_change={"r against s": 0.051}), "over the limit 5.00%, both agents have to look first: r against s 5.10%"),
            ("the velocities are not compared", lambda f, m: f["h"]["times"]["0.2"].pop("speed_change"), "to the finer step: not known"),
            ("OpenFOAM throttled for 10 minutes", lambda f, m: [p["conditions"].update(throttled_ms=[600000] * 5) for p in f["p"]["points"] if p["code"] == "openfoam"], "the processor throttled for"),
            ("the load is known for one run of five", lambda f, m: timed(f)["conditions"].update(load_before=[0.2]), "5 runs, but 1 values of the load"),
            ("throttling known for our runs only", lambda f, m: [p["conditions"].update(throttled_ms=[None] * 5) for p in f["p"]["points"] if p["code"] == "openfoam"], "openfoam: not known; ours: known for every run"),
            ("throttling not known for one run", lambda f, m: timed(f)["conditions"].update(throttled_ms=[0, 0, None, 0, 0]), "ours: known for some runs only"),
            ("the throttling is not recorded", lambda f, m: timed(f)["conditions"].pop("throttled_ms"), "0 of the throttling"),
            ("the errors come from another run than the one that counts", lambda f, m: [o["folder"].update(ours="main-2") for o in every(f, "m")], "main: the errors come from main-2, the run that counts is main"),
            ("the run behind the errors is not named", lambda f, m: [o.pop("folder") for o in every(f, "h")], "holdout: the errors come from None"),
            ("the reference moves too much after its end", lambda f, m: f["h"]["times"]["0.5"].update(late={"run": "x", "from": "0.3", "change": {"T": 1e-3}, "too_large": ["T"]}), "TOO LARGE for T"),
            ("u without OpenFOAM's first step", lambda f, m: f["m"]["times"]["0.2"].pop("first"), "[main] INCOMPLETE: t 0.2: u lacks the effect of OpenFOAM's first time step"),
            ("a large effect of the first step that is not in u", lambda f, m: f["h"]["times"]["0.2"]["first"].update(large=["T"]), "[holdout] INCOMPLETE: t 0.2: u lacks the effect of OpenFOAM's first time step"),
            ("an accuracy file of the other variant", lambda f, m: f["h"].update(variant="one-reaction"), "[holdout] FAIL: accuracy.json is of one-reaction"),
            ("a time that is not a number", lambda f, m: timed(f, "tutorial-tdac").update(seconds=[float("nan")] * 5), "a time is not a positive number"),
            ("a time of 0 s", lambda f, m: timed(f).update(seconds=[0.] * 5), "a time is not a positive number"),
            ("the tutorial's mesh is not measured", lambda f, m: m["accuracy"].pop("tutorial-mesh"), "[tutorial-mesh] INCOMPLETE"),
            ("the tutorial's mesh is not timed", lambda f, m: f["p"].update(points=[p for p in f["p"]["points"] if p["mesh"] != "100x40"]), "openfoam tutorial-tdac on 100x40, 1 ranks: not measured"),
            ("the hold-out on the tutorial's mesh is not measured", lambda f, m: m["accuracy"].pop("holdout-tutorial-mesh"), "[holdout-tutorial-mesh] INCOMPLETE: no accuracy.json"),
            ("the hold-out on the tutorial's mesh against another reference", lambda f, m: [o.update(reference="q") for o in every(f, "ht")], "[holdout-tutorial-mesh] FAIL: t 0.2: not measured against the hold-out run's reference"),
            ("the hold-out on the tutorial's mesh at the old velocity", lambda f, m: m["ours"]["holdout-tutorial-mesh"]["settings"].update(air_velocity="0.1"), "[holdout-tutorial-mesh] FAIL: air_velocity is 0.1"),
            ("the scored hold-out on the tutorial's mesh", lambda f, m: m["ours"]["holdout"]["settings"].update(nx="100", ny="40"), "[holdout] FAIL: our run's settings say 100x40, the spec wants 200x80"),
            ("the hold-out loses mass", lambda f, m: m["ours"]["holdout"].update(max_mass_error=2.1e-3), "largest mass error in the hold-out 0.0021"),
            ("the hold-out loses nitrogen", lambda f, m: m["ours"]["holdout"]["max_element_error"].update(N=2.1e-3), "[elements] FAIL: hold-out: over the limit 0.002: N"),
            ("the tutorial's mesh against another reference", lambda f, m: [o["u"].update(T=0.) for o in every(f, "t")], "[tutorial-mesh] FAIL: t 0.2: not measured against")]
    for n, change, reason in gaps:
        c = run(change, card=True)
        if not any(reason in x for x in c.reasons):
            bad.append(f"{n}: {c.reasons}")
    first_ = lambda f, t, x, parts="mft": [(f[k]["times"][t]["first"].update(in_u=True, large=["T"], change=dict.fromkeys(names, x)), f[k]["times"][t]["u"].update({q: v + x for q, v in f[k]["times"][t]["u"].items()})) for k in parts]
    late_growth = [("growth that only the first step's part of u would allow", lambda f, m: (first_(f, "0.2", 2e-4), field(f, "0.2", "T", "f", ours=2.1e-3)), "[finer] FAIL: t 0.2 T: ours 2.10e-03; scored mesh 1.00e-03 + u without OpenFOAM's first time step 1.0e-03")]
    for n, change, reason in late_growth:
        c = run(change, card=True)
        if not any(reason in x for x in c.reasons):
            bad.append(f"{n}: {c.reasons}")
    cases += late_growth
    fine = [("growth within the rest of u, with the first step's part in it", lambda f, m: (first_(f, "0.2", 2e-4), field(f, "0.2", "T", "f", ours=1.9e-3))),
            ("the reference's state serves for 0.5 s, little change since", lambda f, m: f["h"]["times"]["0.5"].update(late={"run": "x", "from": "0.3", "change": {"T": 1e-5}, "too_large": []})),
            ("the machine never says whether it throttles", lambda f, m: [p["conditions"].update(throttled_ms=[None] * 5) for p in f["p"]["points"]]),
            ("throttled for less than 0.1 % of a run", lambda f, m: timed(f)["conditions"].update(throttled_ms=[49, 0, 0, 0, 0])),
            ("asymmetry and velocities at an ungated time", lambda f, m: f["m"]["times"]["0.05"].update(asymmetry_K={"r": 9.}, speed_change={"r against s": 1.}))]
    bad += [f"{n}: {run(change, card=True).reasons}" for n, change in fine if run(change) != "CLAIMABLE"]
    cases += gaps + fine
    says = lambda c: [l.strip() for l in c.lines[[i for i, l in enumerate(c.lines) if "== Result ==" in l][0]:]]
    ok, miss, slow = run(card=True), run(lambda f, m: [o["runs"]["ours"].update(T=0.011) for o in every(f, "t")], card=True), run(lambda f, m: field(f, "0.3", ours=0.5), card=True)
    results = [("the headline, A and B stand together", [x.split(" times")[0] for x in says(ok) if " times faster" in x],
                ["HEADLINE, same mesh: 20.0", "without reusing chemistry: 10.0", "A, against the tutorial run that sets the bar: 3.0", "B, both on the tutorial's mesh: 15.0"]),
               ("B says that ours meets the bar", "ours on this mesh meets the bar" in says(ok), True),
               ("B says that ours misses the bar, and the headline stands", ("ours on this mesh does NOT meet the bar (3 entries), above" in says(miss), miss.reasons), (True, [])),
               ("a miss of the hold-out on the tutorial's mesh is said and decides nothing", [("and in the hold-out on this mesh it does NOT meet the bar (3 entries), above" in says(c), c.reasons)
                for c in [run(lambda f, m: [o["runs"]["ours"].update(T=0.011) for o in every(f, "ht")], card=True)]], [(True, [])]),
               ("B: a reference that is too uncertain is no miss", "ours on this mesh is INCOMPLETE against the bar (1 entries), above" in
                says(run(lambda f, m: [f[k]["times"]["0.2"]["u"].update(T=0.006) for k in "mft"], card=True)), True),
               ("the claim says from when on the accuracy is judged", [l for l in says(ok) if " times faster" in l and ", with the accuracy judged from 0.2 s on: " not in l], []),
               ("without CLAIMABLE no factor is printed, the times are", (any("times faster" in x for x in slow.lines), sum("no speed-up is quoted" in x for x in slow.lines)), (False, 4))]
    bad += [f"{n}: {got}" for n, got, right in results if got != right]
    cases += results
    steps = [("the change falls with the step", ([4e-4, 2e-4], 6e-4), (2e-4, True)), ("it grows", ([8e-4, 1.2e-3], 2e-3), (2e-3, False)),
             ("it turns back", ([1e-4, 3e-4], 2e-4), (3e-4, False)), ("it falls, then stays", ([4e-4, 2e-4, 2e-4], 8e-4), (8e-4, False)), ("two runs only", ([3e-4], 3e-4), (3e-4, True))]
    bad += [n for n, given, right in steps if step_part(*given) != right]
    cases += steps
    fades = [("the start got smaller", (1e-3, 2e-3, 2.5e-3), []), ("it grew, but is tiny", (2e-4, 1e-4, 2.5e-3), []), ("it grew", (3e-4, 1e-4, 2.5e-3), ["T"]), ("it stayed", (3e-4, 3e-4, 2.5e-3), ["T"])]
    bad += [n for n, given, right in fades if not_faded(*({"T": x} for x in given)) != right]
    cases += fades
    said = [l for l in run(fallback, card=True).lines if "times faster" in l and "HEADLINE" in l]
    void = {"seconds": 41.5, "started": "2026-12-31T10:00Z", "why": "others used 0.30 threads on package 0 (limit 0.2)"}
    out = run(lambda f, m: timed(f).update(discarded=[void]), card=True)
    heat = run(lambda f, m: timed(f)["conditions"].update(throttled_ms=[0, 3, 0, 0, 0]), card=True)
    more = run(lambda f, m: f["p"]["points"].extend([{**copy.deepcopy(timed(f, "tutorial-tdac")), "variant": k, "seconds": x} for k, x in (("plain", [900.]), ("gamg", []), ("native", [3., 4., 9.]))] + [{**copy.deepcopy(timed(f)), "variant": "trial", "seconds": [3., 4., 9.]}]), card=True)
    def spread_out(f, m, s=30.):               # one run of ours at 8 ranks takes s: without reuse (the others 12.5 s, 25 s at 4 ranks) and with the headline's settings (6.25 s, 12.5 s at 4 ranks)
        for kind in ("no-reuse", "headline"):
            next(p for p in f["p"]["points"] if (p["variant"], p["mesh"], p["ranks"]) == (kind, "200x80", 8))["seconds"][2] = s
        spot(f, "ours", "100x40", 8)["seconds"][2] = 2.
    wide, mild = run(spread_out, card=True), run(lambda f, m: spread_out(f, m, 10.), card=True)
    loud = run(lambda f, m: (spot(f, "openfoam", "200x80", 8)["seconds"].__setitem__(0, 132.), spot(f, "openfoam", "200x80", 1).update(seconds=[5000.] * 4 + [5200.])), card=True)
    even = run(lambda f, m: (spot(f, "openfoam", "200x80", 8)["seconds"].__setitem__(0, 130.), spot(f, "openfoam", "100x40", 8)["seconds"].__setitem__(0, 19.5)), card=True)
    def row_of(card, kind, mesh="200x80"):
        i = next(i for i, l in enumerate(card.lines) if all(x in l for x in (kind, mesh, " 8 ranks:")))
        return card.lines[i].split("ranks: ")[1].split(", 5 repeats")[0], card.lines[i + 1]
    result = lambda card, title: next(l.split(": ", 1)[1].split(" times")[0] + " | " + l.split("ours ")[1].split(". CLAIM")[0] for l in says(card) if l.startswith(title))
    row, runs_ = row_of(wide, "no-reuse")
    lower = [("ours without reuse: the slowest run is the time, the spread is shown, all runs are printed", (row, runs_.count("12.50 s"), wide.reasons), ("slowest run      30.00 s, spread 140.0 % (shown, not gated)", 4, [])),
             ("the headline: the same", (*row_of(wide, "headline")[:1], row_of(wide, "headline")[1].count("6.25 s")), ("slowest run      30.00 s, spread 380.0 % (shown, not gated)", 4)),
             ("the headline on the tutorial's mesh: the same", row_of(wide, "headline", "100x40")[0], "slowest run       2.00 s, spread 60.0 % (shown, not gated)"),
             ("the best rank count comes from the slowest runs: 4 and not 8", [result(wide, x) for x in ("HEADLINE", "without reusing chemistry", "A,", "B,")],
              ["10.0 | 200x80 12.5 s on 4 (slowest run)", "5.0 | 200x80 25.0 s on 4 (slowest run)", "1.5 | 200x80 12.5 s on 4 (slowest run)", "9.4 | 100x40 2.0 s on 8 (slowest run)"]),
             ("the factor uses the slowest run, not the median", result(mild, "HEADLINE"), "12.5 | 200x80 10.0 s on 8 (slowest run)"),
             ("OpenFOAM's time stays its median: one slower run within the limit changes no factor", [x.split(" times")[0].split(": ")[1] for x in says(even) if " times faster" in x], ["20.0", "10.0", "3.0", "15.0"]),
             ("OpenFOAM's spread is still gated, 5 % and 3 % for a long run, and is the only reason", [r.split(": ", 1)[1] for r in loud.reasons],
              [f"openfoam tutorial-tdac on 200x80, {n} ranks: spread {x} %" for n, x in ((1, "4.0 % > 3"), (8, "5.6 % > 5"))]),
             ("ours is judged by its slowest run and OpenFOAM by its median, at every point", (spec["performance"]["slowest_run_counts"], [sum(c in l and w in l and "spread" in l for l in wide.lines) for c, w in (("ours ", "slowest run"), ("ours ", "median"), ("openfoam ", "slowest run"), ("openfoam ", "median"))]), (["ours"], [12, 0, 0, 8])),
             ("the throttle time is printed next to each run", any("50.00 s (throttled 0 ms), 50.00 s (throttled 3 ms)" in l for l in heat.lines), True),
             ("a run that does not count is printed and changes nothing", (any("does not count: 41.50 s, started 2026-12-31T10:00Z: others used 0.30" in l for l in out.lines), out.reasons), (True, [])),
             ("tuned and plain runs are printed, a single one is marked, and none of them counts", ([l.split("ranks: ")[1].split(" on ")[0].split() for l in more.lines if "(reported only)" in l], more.reasons),
              ([["single", "run", "900.00", "s"], ["no", "run", "counts"], ["median", "4.00", "s"], ["slowest", "run", "9.00", "s"]], [])),
             ("GRI: the scorecard says why Treact is missing", any("TDAC never reads it" in l for l in more.lines), True),
             ("fallback: the lower speed-up is the result, and it says so", (len(said), ": 10.0 times" in said[0], "up to 4 ranks; the lower of 2 machines" in said[0]), (1, True, True))]
    bad += [f"{n}: {got}" for n, got, right in lower if got != right]
    cases += lower
    far = acc("200x80", 1e-3)                  # OH far off at 0.1 s
    far["times"]["0.1"]["runs"]["ours"]["OH"] = 0.5
    shown = Card()
    accuracy(shown, spec, "gri", far, "main", "200x80")
    at = next(i for i, l in enumerate(shown.lines) if "t = 0.1 s" in l)
    row = next(l for l in shown.lines[at:] if l.startswith("    OH"))
    listed = [("OH at 0.1 s is printed in full", all(x in row for x in ("ours 5.0e-01", "u 1.0e-03", "OpenFOAM 2.0e-02", "ours + u 5.0e-01", "bar 0.01, not gated")), True),
              ("0.1 s says why it gates nothing", all(x in shown.lines[at] for x in ("it gates nothing (Aniruddh, 2026-12-31)", "no settled reference exists")), True),
              ("the times that count", (spec["accuracy"]["gated_times_s"], spec["accuracy"]["shown_times_s"], sorted(spec["accuracy"]["max_uncertainty_over_cap"].items())), ([0.2, 0.3, 0.5], [0.1], [("0.2", 0.25), ("0.3", 0.25), ("0.5", 0.25)]))]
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
        import accuracy as tool
        def small(run, mesh, k, speed=1.):        # one reaction, temperatures and species scaled by k(t); uniform in y except a little of the velocity
            nx, ny = mesh
            for t in ("0.1", "0.2", "0.3", "0.5"):
                if k(t) is None:
                    continue
                d = Path(d_) / run / t
                d.mkdir(parents=True)
                shape = [(i + 0.5) / nx for j in range(ny) for i in range(nx)]
                body = lambda kind, v: f"internalField nonuniform List<{kind}>\n{len(v)}\n(\n" + "\n".join(v) + "\n)\n;\n"
                for n in ("T", "CH4", "O2", "CO2", "H2O", "Qdot"):
                    (d / n).write_text(body("scalar", [f"{1 + k(t) * x * (1 - x):.12g}" for x in shape]))
                (d / "U").write_text(body("vector", [f"({speed * x:.12g} {-x * x:.12g} 0)" for x in shape]))
            (Path(d_) / run / "system").mkdir()
            (Path(d_) / run / "system/blockMeshDict").write_text(f"({nx} {ny} 1)")
        d_ = d + "/tool"
        till = lambda end, f: lambda t: f(t) if float(t) <= end else None
        small("ref", (200, 80), till(0.3, lambda t: 1.)); small("start", (200, 80), till(0.1, lambda t: 1.001))
        small("mid", (100, 40), lambda t: 1.002 if t == "0.5" else 1.001); small("mid-half", (100, 40), lambda t: 1.002, 1.06)
        small("mine", (100, 40), lambda t: 1.); small("of", (100, 40), lambda t: 1.1)
        argv, sys.argv = sys.argv, ["accuracy.py", "--variant", "one-reaction", *(x for k, v in {"ref": "ref", "ref-coarser": "mid", "ref-step": "mid:mid-half", "ref-start": "start:ref@0.1", "ref-late": "mid@0.3"}.items()
                                                                                  for x in (f"--{k}", ":".join(f"{d_}/{y}" for y in v.split(":")))), "--run", f"ours={d_}/mine", "--run", f"openfoam={d_}/of", "--out", f"{d_}/a.json"]
        try:
            with contextlib.redirect_stdout(io.StringIO()) as said_:
                tool.main()
        finally:
            sys.argv = argv
        got = {t: json.loads((Path(d_) / "a.json").read_text())["times"][t] for t in ("0.1", "0.2", "0.3", "0.5")}
        a_, b_ = got["0.3"], got["0.5"]
        small("one", (200, 80), till(0.2, lambda t: 1.0)); small("tenth", (200, 80), till(0.2, lambda t: 1.01)); small("early", (200, 80), till(0.2, lambda t: 1.01 if t == "0.1" else 1.00001)); small("same", (200, 80), till(0.2, lambda t: 1.00001))
        before = (Path(d_) / "a.json").read_text()
        with_, lim = {}, {q: tool.limit_of_u(spec["accuracy"], "0.2", q, got["0.2"]["runs"]["openfoam"][q]) for q in got["0.2"]["u"]}
        small("later", (200, 80), till(0.2, lambda t: 1.001))
        fade = tool.start_part(argparse.Namespace(ref_start=f"{d_}/later:{d_}/ref@0.2", ref=f"{d_}/ref", run=[f"openfoam={d_}/of"]), spec["accuracy"], spec["accuracy"]["fields"]["one-reaction"], lambda s: [Path(x) for x in s.split(",")])
        for k in ("tenth", "same", "early"):
            for v in ("one-reaction", "gri"):
                late_ = json.loads(before)["times"]
                if v == "gri":                                # GRI has more species than the pair
                    for o in late_.values():
                        if o.get("u"):
                            for part in (o["u"], *o["runs"].values()):
                                part.update(dict.fromkeys(("CO", "OH", "NO"), 1e-2))
                tool.add_first([[Path(d_) / "one"], [Path(d_) / k]], spec["accuracy"], v, late_)
                with_[k, v] = late_
        with_["series"] = json.loads(before)["times"]           # the first change is small, the second one is not
        tool.add_first([[Path(d_) / k] for k in ("one", "same", "tenth")], spec["accuracy"], "one-reaction", with_["series"])
    ends = [("the reference's state at 0.3 s serves for 0.5 s", (b_["reference"], b_["late"]["from"], a_.get("late")), ("ref 200x80 at 0.3 s", "0.3", None)),
            ("its uncertainty is the one at 0.3 s plus the whole change since", [q for q in b_["u"] if abs(b_["u"][q] - a_["u"][q] - b_["late"]["change"][q]) > 1e-15 or q == "T" and not b_["late"]["change"][q] > 0], []),
            ("a change above a tenth of the limit is named", (b_["late"]["too_large"], "TOO LARGE" in said_.getvalue()), (["CH4", "CO2", "H2O", "O2", "T", "peak_T"], True)),
            ("a velocity 6 % off is seen", (round(b_["speed_change"]["mid against mid-half"], 3), got["0.1"]["speed_change"]["start against ref"]), (0.057, 0.0)),
            ("whether the start fades by 0.2 s is seen against 0.1 s", (fade["before"] == fade["change"], fade["not_faded"] is None), (True, False)),
            ("a first step that matters at 0.1 s only is in u there and nowhere else", [with_["early", "one-reaction"][t]["first"]["in_u"] for t in ("0.1", "0.2", "0.3", "0.5")], [True, False, False, False]),
            ("a large effect of the first step is in u at every gated time, in full", [(t, q) for t in ("0.1", "0.2", "0.3", "0.5") for x, was in [(with_["tenth", "one-reaction"][t], json.loads(before)["times"][t])]
                                                                                      for q in was["u"] if abs(x["u"][q] - was["u"][q] - x["first"]["change"][q]) > 1e-15 or not x["first"]["in_u"]], []),
            ("of a series of first steps the largest change counts, not the first one", (with_["series"]["0.2"]["first"]["in_u"], [q for q, x in with_["tenth", "one-reaction"]["0.2"]["first"]["change"].items()
                                                                                         if with_["series"]["0.2"]["first"]["change"][q] < x or with_["series"]["0.2"]["first"]["change"][q] > 1.01 * x + 1e-4]), (True, [])),
            ("after the end of the pair its last change counts", [with_["tenth", "one-reaction"][t]["first"]["at"] for t in ("0.1", "0.2", "0.3", "0.5")], ["0.1", "0.2", "0.2", "0.2"]),
            ("what is large is named", sorted(q for q in lim if with_["tenth", "one-reaction"]["0.2"]["first"]["change"][q] > 0.1 * lim[q]), sorted(with_["tenth", "one-reaction"]["0.2"]["first"]["large"])),
            ("a small effect is only noted", [(x["first"]["in_u"], x["first"]["large"], x["u"] == json.loads(before)["times"][t]["u"]) for t, x in with_["same", "one-reaction"].items() if "first" in x], [(True, [], False)] + [(False, [], True)] * 3),
            ("a species that the pair does not have takes the largest change", (with_["tenth", "gri"]["0.2"]["first"]["change"]["OH"], with_["tenth", "gri"]["0.2"]["first"]["change"]["NO"]), (max(with_["tenth", "gri"]["0.2"]["first"]["change"][q] for q in ("CH4", "O2", "CO2", "H2O")),) * 2),
            ("the folder of each run is kept", a_["folder"], {"ours": "mine", "openfoam": "of"})]
    bad += [f"{n}: {got_}" for n, got_, right in ends if got_ != right]
    cases += ends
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

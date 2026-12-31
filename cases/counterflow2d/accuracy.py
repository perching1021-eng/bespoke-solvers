#!/usr/bin/env python3
"""Errors of counterflow2d runs against the reference, as ADR-0010 defines them (O-023). Standard library only. Writes the accuracy.json that
bench/score_counterflow2d.py reads.

  accuracy.py --variant gri --ref DIR[,DIR] --ref-coarser DIR[,DIR] --ref-step A:B[:C...] --run ours=DIR --run openfoam=DIR --out accuracy.json

Runs are directories in OpenFOAM's ascii layout (both codes write it). A list DIR,DIR means: for each time, the first that has it.
Every field is averaged onto the 100x40 mesh first. Uncertainty of the reference, per quantity and time: its change from --ref-coarser (the
next coarser mesh, taken in full although the error left is smaller) plus its change with the time step, from the series A:B:C of runs that differ
in the time step only, largest step first. If the change falls at every halving, the two finest runs count; if not, the whole change from A to C.
--ref-start A:B@T (GRI): two runs on the reference's mesh that differ only in the step of the first 20 ms. Their difference at time T is what is left of the start.
It is added in full to the step's part at every time from T on, except where that part is the same pair already. It has to fade: smaller than at the time
before (0.1 s for 0.2 s, although 0.1 s is only shown), or below a tenth of the limit of the uncertainty (orch, 2026-12-29).
--ref-late DIR@T (GRI hold-out): where the reference ends at T, its state at T also serves for the later times. Their uncertainty is the one at T plus the change from T
to the later time in DIR, a run on the next coarser mesh with the reference's steps. If that change is above a tenth of the limit, the reference itself has to go on.
--ref-first A:B[:C]: one-reaction runs on the reference's mesh that differ only in OpenFOAM's first time step (deltaT), which is the same in all the pairs above. A starts like the reference.
Per quantity, the largest difference between any two of them is one more part of the uncertainty, in full, at every gated time, unless it is below a tenth of the limit for every quantity at every gated time (orch, 2026-12-30).
At times after their end, their difference at the end counts. It serves for GRI too; a species that one reaction does not have takes the largest change of any species.

It prints how far each reference run is from symmetric about the midline: on 400x160 OpenFOAM with maxCo 0.2 was unstable, and this showed it (O-022).
It also compares the largest |Ux| and |Uy| of the runs of a pair: with too large a step false velocities grow, and the symmetry does not show them (orch, 2026-12-30).

With GRI it also counts, over all species whose field varies in the reference, how many are off by more than 1 % and 10 % of their own range
(rms). Reported, not gated: most of them are traces.
"""
import argparse, copy, json, math, re, sys
from pathlib import Path

SPEC = Path(__file__).resolve().parents[2] / "bench/eval/counterflow2d.json"
BASE = (100, 40)
LENGTH = 0.02   # m, both directions


def mesh(run):
    return tuple(map(int, re.search(r"\((\d+) (\d+) 1\)", (run / "system/blockMeshDict").read_text()).groups()))


def values(run, t, name, m):
    s = (run / t / name).read_text()
    u = re.search(r"internalField\s+uniform\s+([^;(]+);", s)
    if u:
        return [float(u.group(1))] * (m[0] * m[1])
    g = re.search(r"internalField\s+nonuniform List<(\w+)>\s*\d+\s*\((.*?)\n\)", s, re.S)
    v = [float(x) for x in re.findall(r"[-+0-9.eE]+", g.group(2))]
    v = v if g.group(1) == "scalar" else (v[0::3], v[1::3])
    if len(v if g.group(1) == "scalar" else v[0]) != m[0] * m[1]:
        sys.exit(f"{run / t / name}: does not have {m[0]}x{m[1]} values")
    return v


def average(v, m, to=BASE):
    a, b = m[0] // to[0], m[1] // to[1]
    if (a * to[0], b * to[1]) != m:
        sys.exit(f"mesh {m} is not a refinement of {to}")
    return [sum(v[(j * b + q) * m[0] + i * a + p] for q in range(b) for p in range(a)) / (a * b) for j in range(to[1]) for i in range(to[0])]


def asymmetry(T, m):
    """Largest difference of T between the two halves of the domain [K]. The case is symmetric about its midline; an OpenFOAM run with too large a step is not."""
    nx, ny = m
    return max(abs(T[j * nx + i] - T[(ny - 1 - j) * nx + i]) for j in range(ny // 2) for i in range(nx))


def flame_position(T, to=BASE):
    """x [mm] of the largest T on the centreline: a parabola through the hottest cell and its neighbours."""
    nx, ny = to
    row = [0.5 * (T[(ny // 2 - 1) * nx + i] + T[(ny // 2) * nx + i]) for i in range(nx)]
    i = min(max(row.index(max(row)), 1), nx - 2)
    a, b, c = row[i - 1:i + 2]
    curve = a - 2 * b + c
    return (i + 0.5 + (0.5 * (a - c) / curve if curve else 0)) * 1e3 * LENGTH / nx


def state(runs, t, names):
    for run in runs:
        if (run / t / "T").is_file():
            m = mesh(run)
            d = {n: values(run, t, n, m) for n in names if n not in ("Ux", "Uy")}
            d["Ux"], d["Uy"] = values(run, t, "U", m)
            lopsided, speed = asymmetry(d["T"], m), [max(map(abs, d[n])) for n in ("Ux", "Uy")]
            heat = sum(values(run, t, "Qdot", m)) * LENGTH * LENGTH / (m[0] * m[1])
            d = {n: average(v, m) for n, v in d.items()}
            return {"fields": d, "heat": heat, "peak_T": max(d["T"]), "flame_mm": flame_position(d["T"]), "mesh": f"{m[0]}x{m[1]}", "run": run.name, "asymmetry_K": lopsided, "speed": speed}
    return None


def speed_change(a, finer):
    """How far the largest |Ux| or |Uy| of a run is from that of its partner with the finer step, relative."""
    return max(abs(x - y) / y for x, y in zip(a["speed"], finer["speed"]))


def limit_of_u(acc, t, q, of):
    """How large the uncertainty of the reference may be."""
    return min(acc["max_uncertainty_over_cap"].get(t, 0.25) * acc["caps"].get(q, acc["caps"]["fields"]), acc["max_uncertainty_over_openfoam"] * of)


def errors(a, ref):
    """rms over the reference's range per field, the relative error of heat and peak T, the distance of the flame; and the largest pointwise errors."""
    e, worst = {}, {}
    for n, r in ref["fields"].items():
        span = max(r) - min(r) or 1.0
        d = [abs(x - y) for x, y in zip(a["fields"][n], r)]
        e[n], worst[n] = math.sqrt(sum(x * x for x in d) / len(d)) / span, max(d) / span
    for n in ("heat", "peak_T"):
        e[n] = abs(a[n] / ref[n] - 1)
    e["flame_mm"] = abs(a["flame_mm"] - ref["flame_mm"])
    return e, worst


def species_names(run, t):
    """The species in a time directory: scalar fields without a dimension."""
    if not (run / t).is_dir():
        return []
    head = {f.name: f.read_text()[:2000] for f in (run / t).iterdir() if f.is_file()}
    return sorted(n for n, h in head.items() if "volScalarField" in h and re.search(r"dimensions\s+\[0 0 0 0 0 0 0\]", h) and n != "Ydefault")


def species(run, ref, t, t_ref=None):
    """Every species' rms error over its own range in the reference, on the 100x40 mesh; and how many exceed 1 % and 10 %."""
    t_ref = t_ref or t
    e, absent, names, rest = {}, [], species_names(ref, t_ref), None
    have = [n for n in names if (run / t / n).is_file()]
    if len(names) - len(have) == 1:            # our solver leaves out the inert: it is what the others leave of 1
        m = mesh(run)
        rest = [1 - sum(x) for x in zip(*(values(run, t, n, m) for n in have))]
    for n in names:
        r = average(values(ref, t_ref, n, mesh(ref)), mesh(ref))
        span = max(r) - min(r)
        if span <= 0:
            continue
        if n not in have and rest is None:
            absent.append(n)
            continue
        a = average(values(run, t, n, mesh(run)) if n in have else rest, mesh(run))
        e[n] = math.sqrt(sum((x - y) ** 2 for x, y in zip(a, r)) / len(r)) / span
    return {"over_1pct": sum(x > 0.01 for x in e.values()), "over_10pct": sum(x > 0.1 for x in e.values()), "of": len(e), "absent": absent, "errors": e}


def step_part(changes, whole):
    """The time step's part of u: the last change if the changes fall along the series, else the whole change (or a single one, if larger). And whether they fall."""
    falls = all(b < a for a, b in zip(changes, changes[1:]))
    return (changes[-1] if falls else max(whole, *changes)), falls


def not_faded(change, before, limit):
    """The quantities for which what is left of the start neither got smaller nor is below a tenth of the limit of u."""
    return sorted(q for q in change if change[q] >= before[q] and change[q] >= 0.1 * limit[q])


def start_part(a, acc, names, dirs):
    """What --ref-start gives: the pair, the time, the change per quantity, the change at the gated time before and what has not faded (None: no earlier time to compare with)."""
    pair, at = a.ref_start.rsplit("@", 1)
    pair = [dirs(x) for x in pair.split(":")]
    both = lambda t: [state(x, t, names) for x in pair]
    two = both(at)
    if len(two) != 2 or None in two:
        sys.exit(f"--ref-start: not both runs have a state at {at} s")
    out = {"pair": [x["run"] for x in two], "at": at, "change": errors(*two)[0], "speed_change": speed_change(*two), "before": None, "not_faded": None}
    earlier = [f"{t:g}" for t in acc["shown_times_s"] + acc["gated_times_s"] if t < float(at)]
    if earlier:
        old = both(earlier[-1])
        of = next((state(dirs(r.split("=", 1)[1]), at, names) for r in a.run if r.startswith("openfoam=")), None)
        if None in old or not of:
            sys.exit(f"--ref-start: whether the start fades needs both runs at {earlier[-1]} s and --run openfoam=DIR")
        of = errors(of, state(dirs(a.ref), at, names))[0]
        limit = {q: limit_of_u(acc, at, q, of[q]) for q in out["change"]}
        out["before"] = errors(*old)[0]
        out["not_faded"] = not_faded(out["change"], out["before"], limit)
    return out


def start_line(x):
    if x["not_faded"] is None:
        return f"whether the start fades is not checked: the pair has no gated time before {x['at']} s"
    return "the start has NOT faded for " + ", ".join(x["not_faded"]) if x["not_faded"] else "the start fades for every quantity"


def late_line(x):
    return (f"in u: the change since {x['from']} s, where the reference ends ({x['run']}): " + " ".join(f"{q} {v:.1e}" for q, v in x["change"].items())
            + ("; TOO LARGE for " + ", ".join(x["too_large"]) + ", the reference has to go on" if x["too_large"] else "; below a tenth of the limit everywhere"))


def add_first(series, acc, variant, times):
    """Adds what --ref-first gives to u at every gated time, in full, or only notes it where it is below a tenth of the limit everywhere. At a time that is only shown it is always in u,
    and its size there says nothing about the gated ones. times: the result so far, changed in place."""
    names, last, large = acc["fields"]["one-reaction"], None, []
    want = [q for q in acc["fields"][variant] + (["NO"] if variant == "gri" else []) + ["heat", "peak_T", "flame_mm"]]
    shown, gated = ([f"{t:g}" for t in acc[k]] for k in ("shown_times_s", "gated_times_s"))
    for t in shown + gated:
        runs = [state(x, t, names) for x in series]
        if None not in runs:
            pairs = [(x, y) for i, x in enumerate(runs) for y in runs[i + 1:]]
            parts = [errors(x, y)[0] for x, y in pairs]
            e = {q: max(p[q] for p in parts) for q in parts[0]}      # the change need not fall with the step: the outlets switch at times that depend on it
            most = max(e[q] for q in names if q not in ("T", "Ux", "Uy"))
            last = {"pair": [x["run"] for x in runs], "mesh": runs[1]["mesh"], "at": t, "change": {q: e.get(q, most) for q in want}, "speed_change": max(speed_change(x, y) for x, y in pairs)}
        if not last and t in shown:
            continue
        if not last:
            sys.exit(f"--ref-first: not all of its runs have a state at {t} s")
        o = times[t]
        if not o.get("u"):
            continue
        if "openfoam" not in o["runs"]:
            sys.exit("--ref-first needs --run openfoam=DIR: the limit of u depends on its error")
        o["first"] = copy.deepcopy(last)
        o["first"]["large"] = [q for q in want if q in o["u"] and last["change"][q] > 0.1 * limit_of_u(acc, t, q, o["runs"]["openfoam"][q])]
        large += o["first"]["large"] if t in gated else []
    for t in shown + gated:
        o = times[t]
        if "first" in o:
            o["first"]["in_u"] = bool(large) or t in shown
            if o["first"]["in_u"]:
                o["u"] = {q: v + o["first"]["change"][q] for q, v in o["u"].items()}


def first_line(x):
    return (("in u" if x["in_u"] else "NOT in u, below a tenth of the limit everywhere") + f": OpenFOAM's first time step, {' against '.join(x['pair'])} at {x['at']} s: "
            + " ".join(f"{q} {v:.1e}" for q, v in x["change"].items()))


def species_line(x):
    worst = sorted(x["errors"], key=x["errors"].get, reverse=True)[:4]
    return (f"{x['over_1pct']} of {x['of']} off by more than 1 % of their range, {x['over_10pct']} by more than 10 %; worst "
            + ", ".join(f"{n} {x['errors'][n]:.1e}" for n in worst) + (f"; not written by this run: {' '.join(x['absent'])}" if x["absent"] else ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--variant", required=True)
    for o in ("--ref", "--ref-coarser"):
        ap.add_argument(o, required=True)
    ap.add_argument("--ref-step", required=True, action="append", help="A:B[:C...], runs that differ in time step only, largest step first; repeat it for other times")
    ap.add_argument("--ref-start", help="A:B@T, what is left of the start at time T, added to the step's part from T on")
    ap.add_argument("--ref-late", help="DIR@T, the reference's state at T serves for later times; DIR gives the change since T, added to u")
    ap.add_argument("--ref-first", help="A:B[:C], one-reaction runs that differ only in the first time step; each may be a list DIR,DIR")
    ap.add_argument("--run", action="append", default=[], help="name=DIR")
    ap.add_argument("--spec", default=SPEC)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    acc = json.loads(Path(a.spec).read_text())["accuracy"]
    names = acc["fields"][a.variant] + (["NO"] if a.variant == "gri" else [])
    dirs = lambda s: [Path(x) for x in s.split(",")]
    start = start_part(a, acc, names, dirs) if a.ref_start else None
    res = {"variant": a.variant, "uncertainty": "change from the next coarser mesh + change with the time step", "times": {}}
    for t in [f"{x:g}" for x in acc["reported_times_s"] + acc["shown_times_s"] + acc["gated_times_s"]]:
        at, late = t, None                                    # at: the time of the reference's state
        ref = state(dirs(a.ref), t, names)
        if not ref and a.ref_late and float(t) > float(a.ref_late.rsplit("@", 1)[1]):
            where, at = a.ref_late.rsplit("@", 1)
            ref, now, then = state(dirs(a.ref), at, names), state(dirs(where), t, names), state(dirs(where), at, names)
            if not (ref and now and then):
                sys.exit(f"--ref-late: the reference at {at} s or {where} at {at} and {t} s is missing")
            late = {"run": f"{now['run']} {now['mesh']}", "from": at, "change": errors(now, then)[0]}
        coarser = state(dirs(a.ref_coarser), at, names)
        if not ref:
            res["times"][t] = {"missing": "reference"}
            continue
        out = {"reference": f"{ref['run']} {ref['mesh']} at {at} s", "u": None, "runs": {}, "largest": {}}
        step = None
        checked = [ref] + ([coarser] if coarser else [])
        for series in a.ref_step:
            have = [s for s in (state([Path(p)], at, names) for p in series.split(":")) if s]
            checked += have
            if len(have) > 1 and not step:
                changes, whole = [errors(x, y)[0] for x, y in zip(have, have[1:])], errors(have[0], have[-1])[0]
                parts = {q: step_part([c[q] for c in changes], whole[q]) for q in whole}
                step = {q: v for q, (v, _) in parts.items()}
                out["step_series"] = [s["run"] for s in have]
                out["speed_change"] = {f"{x['run']} against {y['run']}": speed_change(x, y) for x, y in zip(have, have[1:])}
                out["step_not_falling"] = {q: {"changes": [c[q] for c in changes], "whole": parts[q][0]} for q, (_, falls) in parts.items() if not falls}
        if start and float(at) == float(start["at"]):
            out.setdefault("speed_change", {})[" against ".join(start["pair"])] = start["speed_change"]
        if start and step and float(at) >= float(start["at"]) and out["step_series"] != start["pair"]:
            step = {q: v + start["change"][q] for q, v in step.items()}
            out["start"] = start
        if coarser and coarser["mesh"] != ref["mesh"] and step:
            by_mesh = errors(coarser, ref)[0]
            out["u"] = {q: by_mesh[q] + step[q] + (late["change"][q] if late else 0) for q in by_mesh}
        out["asymmetry_K"] = {f"{s['run']} {s['mesh']}": s["asymmetry_K"] for s in checked}
        for r in a.run:
            name, where = r.split("=", 1)
            s = state(dirs(where), t, names)
            if s:
                out["runs"][name], out["largest"][name] = errors(s, ref)
                out.setdefault("mesh", {})[name] = s["mesh"]
                out.setdefault("folder", {})[name] = s["run"]
                if a.variant == "gri":
                    first = lambda runs, t: next(x for x in runs if (x / t / "T").is_file())
                    out.setdefault("species", {})[name] = species(first(dirs(where), t), first(dirs(a.ref), at), t, at)
        if late:
            of = out["runs"].get("openfoam")
            if not of:
                sys.exit("--ref-late needs --run openfoam=DIR: the limit of u depends on its error")
            late["too_large"] = sorted(q for q in acc["fields"][a.variant] + ["heat", "peak_T", "flame_mm"] if late["change"][q] > 0.1 * limit_of_u(acc, t, q, of[q]))
            out["late"] = late
        res["times"][t] = out
    if a.ref_first:
        add_first([dirs(x) for x in a.ref_first.split(":")], acc, a.variant, res["times"])
    Path(a.out).write_text(json.dumps(res, indent=1))
    for t, o in res["times"].items():
        if "missing" in o:
            print(f"t {t}: no reference run has it"); continue
        print(f"t {t}  reference {o['reference']}")
        print("  largest difference of T between the two halves [K]: " + ", ".join(f"{n} {x:.1g}" for n, x in o["asymmetry_K"].items()))
        if o.get("speed_change"):
            print("  largest velocities, change to the finer step: " + ", ".join(f"{n} {100 * x:.2g} %" for n, x in o["speed_change"].items()))
        for q, x in o.get("step_not_falling", {}).items():
            print(f"  {q}: halving the step does not reduce the change ({', '.join(f'{c:.1e}' for c in x['changes'])}); the whole change {x['whole']:.1e} counts")
        if "start" in o:
            x = o["start"]
            print(f"  in u: what is left of the start at {x['at']} s ({' against '.join(x['pair'])}): " + " ".join(f"{q} {v:.1e}" for q, v in x["change"].items()))
            print("  " + start_line(x))
        if "late" in o:
            print("  " + late_line(o["late"]))
        if "first" in o:
            print("  " + first_line(o["first"]))
        for n, e in [("u", o["u"])] + list(o["runs"].items()):
            print(f"  {n:10s} " + (" ".join(f"{q} {v:.1e}" for q, v in e.items()) if e else "not known: needs a coarser mesh and at least two time steps at this time"))
        for n, x in o.get("species", {}).items():
            print(f"  {n:10s} all species: {species_line(x)}")


if __name__ == "__main__":
    main()

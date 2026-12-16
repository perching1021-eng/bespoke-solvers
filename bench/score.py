#!/usr/bin/env python3
"""Scorecard: one command that says whether a speedup claim is valid (ADR-0007).

  python3 bench/score.py --manifest results/eval/manifest.json [--spec bench/eval/spec.json] [--json out.json]

The manifest lists the evidence (template: bench/eval/manifest.example.json):
  accuracy   compare.py errors.json with the bespoke and OpenFOAM runs (+ --halves for sigma)
  holdout    errors.json per hold-out case (e.g. chan590), same solver settings
  configs    run.json of the main and hold-out runs (checks that nothing was retuned)
  perf       run_scaling.py records per code, per size, on one or more machines (with --mpicount)
  latency    base + injected-latency records per code (measured latency exposure)
  comm       optional: run_scaling --mpicount records per code for the projection; without it the perf records are used
             (perf timing is better taken without the LD_PRELOAD shim, so the two can be separate runs). Labelled by size
             ({size: path | {long, short}}) and with spec codes.<code>.geometry, the geometry model is used
             (bench/model/geometry.py: subdomain geometry, the same physical problem for both codes); a list uses project.py
  dt         optional time-step override per code
  refinement errors.json with our run on a mesh refined in every direction (+ its run.json): ADR-0007 gate B.3b (O-009)

Gates (all must pass for CLAIMABLE): accuracy with statistical margin, required hold-outs, no
retuning, record quality (repeats, noise), replication on >= 2 machines. Projections to large p are
reported but never gate anything: they are PROJECTED under ASSUMED network parameters.
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "bench" / "model"))
import project as model  # noqa: E402
import geometry  # noqa: E402

PASS, FAIL, INC = "PASS", "FAIL", "INCOMPLETE"


def resolve(p, base):
    path = Path(p).expanduser()   # A-062 (B6): registered manifests carry ~/... (host paths redacted)
    if not path.is_absolute():
        path = (base / path) if (base / path).exists() else (ROOT / path)
    return path


def load(p, base):
    return json.loads(resolve(p, base).read_text())


def thermal_notes(p, base):
    """The harness's thermal state for one perf record: bench/perf_channel395.sh (#127) writes state.txt next to record.json, with
    a 'state <series>-start ...' and a 'state <series>-end ...' line per series and a TIMEOUT line when the cool-down gave up.
    Returns (summary lines, warnings). WARN when pkg_throttle_count rose between a series' start and end (heating inside the
    series), or after a TIMEOUT. A record without state.txt (older harness) gives ([], [])."""
    st = resolve(p, base).parent / "state.txt"
    if not st.exists():
        return [], []
    ends, warns, summ = {}, [], []
    starts = {}
    for line in st.read_text().splitlines():
        w = line.split()
        if w[:1] == ["state"] and len(w) >= 3 and w[1].rsplit("-", 1)[-1] in ("start", "end"):
            series, edge = w[1].rsplit("-", 1)
            (starts if edge == "start" else ends)[series] = dict(zip(w[3::2], w[4::2]))
        elif "TIMEOUT" in line:
            warns.append("cool-down TIMEOUT before the series: " + line.strip())
    for series, a in starts.items():
        b = ends.get(series)
        if b is None:
            warns.append(f"{series}: no end line (series interrupted?)")
            continue
        summ.append(f"{series}: pkg {a.get('pkg_C', 'n/a')} -> {b.get('pkg_C', 'n/a')} C, "
                    f"throttle count {a.get('pkg_throttle_count', 'n/a')} -> {b.get('pkg_throttle_count', 'n/a')}")
        t0, t1 = a.get("pkg_throttle_count", ""), b.get("pkg_throttle_count", "")
        if t0.isdigit() and t1.isdigit() and int(t1) > int(t0):
            warns.append(f"{series}: package throttle count rose {t0} -> {t1} during the series (heating inside it)")
    return summ, warns


def worst(*states):
    return FAIL if FAIL in states else INC if INC in states else PASS


class Card:
    def __init__(self):
        self.lines, self.data, self.reasons, self.thermal = [], {}, [], []

    def h(self, t):
        self.lines.append(f"\n== {t} ==")

    def p(self, t=""):
        self.lines.append(t)

    def why(self, gate, state, msg):
        if state != PASS:
            self.reasons.append(f"[{gate}] {msg}")


# --------------------------------------------------------------------------- gates
def margin_check(card, gate, run, bars, spec_acc):
    k = spec_acc["uncertainty_k"]
    sig = run.get("sigma")
    states = []
    card.p(f"  {'q':<8} {'eps':>8} {'sigma':>8} {'eps+k*s':>9} {'bar':>8}  result")
    for q in spec_acc["quantities"]:
        eps = run[q]
        s = sig.get(q) if sig else None
        if s is None and spec_acc.get("require_halves", True):
            st = INC
            card.why(gate, st, f"{q}: no sigma (pass --halves to compare.py)")
        val = eps + k * (s or 0.0)
        st = PASS if val <= bars[q] else FAIL
        if s is None and spec_acc.get("require_halves", True):
            st = INC if st == PASS else FAIL
        if st == FAIL:
            card.why(gate, st, f"{q}: eps+k*sigma={val:.4f} > bar {bars[q]:.4f}")
        states.append(st)
        card.p(f"  {q:<8} {eps:>8.4f} {(s if s is not None else float('nan')):>8.4f} {val:>9.4f} {bars[q]:>8.4f}  {st}")
    return worst(*states)


def re_window_check(card, gate, run, re_target, re_bar_rel, wmin):
    """A-062 (B4): Re_tau and the averaging window, for a run other than the 395 scorecard run (hold-out, refinement): the relative
    Re_tau error within the 395 bar's relative size (|Re_OF - 395| / 395 + re_tau_slack_rel), and the window >= the minimum."""
    re = run.get("Re_tau")
    rel = abs(re - re_target) / re_target if re is not None else None
    re_st = PASS if rel is not None and rel <= re_bar_rel else FAIL
    card.p(f"  Re_tau: {re if re is None else round(re, 1)} vs {re_target}, |err| {rel if rel is None else f'{rel:.1%}'} "
           f"<= {re_bar_rel:.1%}  {re_st}")
    card.why(gate, re_st, f"Re_tau error {rel if rel is None else f'{rel:.1%}'} > {re_bar_rel:.1%}")
    win = run.get("avg_window_eddy_turnovers")
    if wmin is None:
        w_st = INC
        card.why(gate, w_st, "spec.accuracy.min_avg_window_eddy_turnovers is unset")
    else:
        w_st = PASS if (win is not None and win >= wmin) else FAIL
        card.why(gate, w_st, f"averaging window {win} < {wmin}")
    card.p(f"  averaging window: {win} >= {wmin} eddy turnovers  {w_st}")
    return worst(re_st, w_st)


def re_bar_rel(spec, man, base):
    """The 395 Re_tau bar as a fraction of 395 (None without accuracy evidence)."""
    m = man.get("accuracy")
    if not m:
        return None
    of = load(m["file"], base)["runs"][m.get("openfoam", "OF")]
    re0 = spec["case"]["re_tau"]
    return (abs(of["Re_tau"] - re0) + spec["accuracy"]["re_tau_slack_rel"] * re0) / re0


def gate_accuracy(card, spec, man, base):
    acc = spec["accuracy"]
    card.h("1. Accuracy vs DNS (with statistical margin)")
    m = man.get("accuracy")
    if not m:
        card.p("  missing in manifest")
        card.why("accuracy", INC, "no accuracy evidence")
        return INC, None
    e = load(m["file"], base)["runs"]
    ours, of = e[m.get("ours", "ours")], e[m.get("openfoam", "OF")]
    bars = {q: of[q] + acc["slack"] for q in acc["quantities"]}
    st = margin_check(card, "accuracy", ours, bars, acc)
    re_bar = abs(of["Re_tau"] - spec["case"]["re_tau"]) + acc["re_tau_slack_rel"] * spec["case"]["re_tau"]
    re_err = abs(ours["Re_tau"] - spec["case"]["re_tau"])
    re_st = PASS if re_err <= re_bar else FAIL
    card.p(f"  Re_tau: ours {ours['Re_tau']:.1f}, OF {of['Re_tau']:.1f}, |err| {re_err:.1f} <= {re_bar:.1f}  {re_st}")
    card.why("accuracy", re_st, f"Re_tau error {re_err:.1f} > {re_bar:.1f}")
    win, wmin = ours.get("avg_window_eddy_turnovers"), acc.get("min_avg_window_eddy_turnovers")
    if wmin is None:
        w_st = INC
        card.p(f"  averaging window: {win} eddy turnovers; minimum UNSET in spec (T-004)")
        card.why("accuracy", w_st, "spec.accuracy.min_avg_window_eddy_turnovers is unset")
    else:
        w_st = PASS if (win is not None and win >= wmin) else FAIL
        card.p(f"  averaging window: {win} >= {wmin} eddy turnovers  {w_st}")
        card.why("accuracy", w_st, f"averaging window {win} < {wmin}")
    return worst(st, re_st, w_st), bars


def gate_holdout(card, spec, man, base, bars):
    card.h("2. Hold-out cases (no retuning)")
    states = []
    for case in spec["holdout"]["cases"]:
        name, req = case["name"], case["required"]
        h = man.get("holdout", {}).get(name)
        if not h or bars is None:
            st = INC if req else PASS
            card.p(f"  {name}: {'missing' if not h else 'needs the 395 bar first'}{' (required)' if req else ' (optional)'}")
            card.why("holdout", st, f"{name} missing")
            states.append(st)
            continue
        card.p(f"  {name} (bar = the absolute 395 bar):")
        run = load(h["file"], base)["runs"][h.get("ours", "ours")]
        states.append(margin_check(card, f"holdout:{name}", run, bars, spec["accuracy"]))
        states.append(re_window_check(card, f"holdout:{name}", run, case["re_tau"], re_bar_rel(spec, man, base),
                                      spec["accuracy"].get("min_avg_window_eddy_turnovers")))
    # retuning check
    cfg = man.get("configs", {})
    if "main" in cfg:
        main = load(cfg["main"], base).get("config", {})
        allowed = spec["holdout"]["allowed_config_keys"]
        for k, v in cfg.items():
            if k == "main":
                continue
            other = load(v, base).get("config", {})
            diff = sorted(x for x in set(main) | set(other) if main.get(x) != other.get(x))
            bad = [x for x in diff if not any(fnmatch.fnmatch(x, pat) for pat in allowed)]
            st = FAIL if bad else PASS
            card.p(f"  config diff main vs {k}: {len(diff)} keys differ, disallowed: {bad or 'none'}  {st}")
            card.why("holdout", st, f"retuned keys in {k}: {bad}")
            states.append(st)
    else:
        card.p("  config check: no run.json configs in manifest")
        card.why("holdout", INC, "no configs to check for retuning")
        states.append(INC)
    return worst(*states) if states else INC


def gate_refinement(card, spec, man, base, bars):
    """ADR-0007 gate B.3b (O-009): our solver on a mesh refined by >= min_factor in EVERY direction, with nothing else changed, must
    (a) not be significantly worse than the scorecard run on any quantity: eps_ref - eps_base <= k * sqrt(sigma_ref^2 + sigma_base^2),
    where a growth (> 0) counts only if k * sigma_comb <= accuracy.slack, else INCOMPLETE (A-062 B3: no reward for noise),
    and (b) pass the same bar itself. Guards against a coarse mesh that passes by cancelling errors. "Not worse" rather than
    "strictly better": per-quantity LES errors are not monotone under refinement, and the halves' sigma limits what can be resolved."""
    rs = spec.get("refinement")
    if not rs:
        return PASS
    card.h("2b. Refinement consistency (ours, mesh refined in every direction)")
    m, acc = man.get("refinement"), man.get("accuracy")
    if not m or not acc or bars is None:
        st = INC if rs.get("required", True) else PASS
        card.p("  missing" + ("" if m else " (no 'refinement' entry in the manifest)"))
        card.why("refinement", st, "no refined-mesh evidence" if not m else "needs the accuracy gate first")
        return st
    b = load(acc["file"], base)["runs"][acc.get("ours", "ours")]
    r = load(m["file"], base)["runs"][m.get("refined", "refined")]
    k = spec["accuracy"]["uncertainty_k"]
    states = []
    cfg = man.get("configs", {})
    if "main" not in cfg or "config" not in m:
        card.p("  config check: needs configs.main and refinement.config (run.json)")
        card.why("refinement", INC, "no run.json configs to check the refinement")
        states.append(INC)
    else:
        cb, cr = load(cfg["main"], base).get("config", {}), load(m["config"], base).get("config", {})
        try:
            num = lambda v: float(str(v).split()[0])          # run.json values may carry a note: "40  (grid file)"
            f = min(num(cr[f"grid.{d}"]) / num(cb[f"grid.{d}"]) for d in ("nx", "ny", "nz"))
        except (KeyError, ValueError, IndexError, ZeroDivisionError):
            f = None
        f_st = PASS if f is not None and f >= rs["min_factor"] else FAIL
        card.p(f"  smallest refinement factor over x, y, z: {f if f is None else round(f, 3)} (>= {rs['min_factor']})  {f_st}")
        card.why("refinement", f_st, f"refinement factor {f} < {rs['min_factor']} in some direction")
        diff = sorted(x for x in set(cb) | set(cr) if cb.get(x) != cr.get(x))
        bad = [x for x in diff if not any(fnmatch.fnmatch(x, pat) for pat in rs["allowed_config_keys"])]
        c_st = FAIL if bad else PASS
        card.p(f"  config diff scorecard run vs refined run: {len(diff)} keys differ, disallowed: {bad or 'none'}  {c_st}")
        card.why("refinement", c_st, f"refined run changed more than the grid: {bad}")
        states += [f_st, c_st]
    sb, sr = b.get("sigma") or {}, r.get("sigma") or {}
    card.p(f"  {'q':<8} {'eps_base':>9} {'eps_ref':>9} {'change':>9} {'k*s_comb':>9}  not worse?")
    for q in spec["accuracy"]["quantities"]:
        if sb.get(q) is None or sr.get(q) is None:
            states.append(INC)
            card.why("refinement", INC, f"{q}: no sigma for the base or the refined run")
            continue
        d, tol = r[q] - b[q], k * math.hypot(sb[q], sr[q])
        # A-062 (B3): "not significantly worse" alone rewards noise (a larger sigma widens the tolerance, so a noisier pair passes
        # where a better-averaged one fails). An error that grew is accepted only if the pair resolves changes of the accuracy
        # slack: k * sigma_comb <= slack; otherwise the gate cannot tell and says INCOMPLETE (average longer). A change <= 0 passes.
        res = spec["accuracy"]["slack"]
        if d <= 0:
            st = PASS
        elif tol > res:
            st = INC
            card.why("refinement", st, f"{q}: error grows by {d:.4f} and k*sigma_comb {tol:.4f} > slack {res:.4f}: not resolved")
        else:
            st = PASS if d <= tol else FAIL
            card.why("refinement", st, f"{q}: error grows under refinement by {d:.4f} > {tol:.4f}")
        states.append(st)
        card.p(f"  {q:<8} {b[q]:>9.4f} {r[q]:>9.4f} {d:>+9.4f} {tol:>9.4f}  {st}")
    card.p("  refined run against the bar:")
    states.append(margin_check(card, "refinement", r, bars, spec["accuracy"]))
    states.append(re_window_check(card, "refinement", r, spec["case"]["re_tau"], re_bar_rel(spec, man, base),
                                  spec["accuracy"].get("min_avg_window_eddy_turnovers")))
    return worst(*states)


def spread_pct(pt):
    """A-062 (B5): the point's spread, (max - min) / median in %, on the quantity the speedup uses: time_per_step_s when every run
    has it (the median the ratio takes), else wall_s (the record's own spread_pct, run_scaling.py)."""
    tps = [r.get("time_per_step_s") for r in pt.get("runs", [])]
    if tps and all(t for t in tps):
        m = statistics.median(tps)
        return 100.0 * (max(tps) - min(tps)) / m if m else None
    return pt.get("spread_pct")


def pt_stats(rec, np_):
    pt = next(p for p in rec["points"] if p["np"] == np_ and p.get("threads", 1) == 1)
    return pt


def gate_perf(card, spec, man, base):
    card.h("3. Measured performance (laptops), cost per eddy-turnover at matched accuracy")
    perf = man.get("perf", {})
    if "ours" not in perf or "openfoam" not in perf:
        card.p("  missing perf records for ours and/or openfoam")
        card.why("perf", INC, "perf records missing")
        return INC, {}
    ps = spec["performance"]
    case = spec["case"]
    ut = case["re_tau"] * case["nu"] / case["delta"]
    states, speedups = [], {}
    for size in ps["sizes"]:
        ro_p, rf_p = perf["ours"].get(size, []), perf["openfoam"].get(size, [])
        ro_p, rf_p = (ro_p if isinstance(ro_p, list) else [ro_p]), (rf_p if isinstance(rf_p, list) else [rf_p])
        ro, rf = [load(x, base) for x in ro_p], [load(x, base) for x in rf_p]
        for rec_o, path_o in zip(ro, ro_p):
            mach = rec_o.get("machine")
            jf = next((j for j, r in enumerate(rf) if r.get("machine") == mach), None)
            if jf is None:
                continue
            rec_f, path_f = rf[jf], rf_p[jf]
            common = sorted({p["np"] for p in rec_o["points"]} & {p["np"] for p in rec_f["points"]})
            card.p(f"  size={size} machine={mach}")
            for lbl, pth in (("ours", path_o), ("OF", path_f)):   # #127's precondition state; a WARN never changes a gate
                summ, warns = thermal_notes(pth, base)
                for s_ in summ:
                    card.p(f"    thermal {lbl}: {s_}")
                for w_ in warns:
                    card.p(f"    WARN thermal {lbl}: {w_}")
                    card.thermal.append(f"{size}/{mach}/{lbl}: {w_}")
            card.p(f"    {'np':>4} {'T_ours[s]':>11} {'T_OF[s]':>11} {'dt_ours':>9} {'dt_OF':>9} {'speedup':>8}  quality")
            for n in common:
                po, pf = pt_stats(rec_o, n), pt_stats(rec_f, n)
                dto = man.get("dt", {}).get("ours") or po["median_run"].get("dt")
                dtf = man.get("dt", {}).get("openfoam") or pf["median_run"].get("dt")
                To = po.get("median_time_per_step_s") or po["median_wall_s"]
                Tf = pf.get("median_time_per_step_s") or pf["median_wall_s"]
                q_bad = [f"{lbl}: {len(p['runs'])} repeats" for lbl, p in (("ours", po), ("OF", pf))
                         if len(p["runs"]) < ps["min_repeats"]]
                q_bad += [f"{lbl}: spread {spread_pct(p):.1f}%" for lbl, p in (("ours", po), ("OF", pf))
                          if (spread_pct(p) or 0) > ps["max_spread_pct"]]
                if dto and dtf:
                    Co, Cf = n * To / (dto * ut / case["delta"]), n * Tf / (dtf * ut / case["delta"])
                    S = Cf / Co
                else:
                    S = None
                    q_bad.append("dt unknown")
                st = PASS if not q_bad else FAIL
                states.append(st)
                card.why("perf", st, f"{size}/{mach}/np{n}: " + "; ".join(q_bad))
                speedups.setdefault(size, {}).setdefault(mach, {})[n] = S
                card.p(f"    {n:>4} {To:>11.4g} {Tf:>11.4g} {dto or float('nan'):>9.3g} {dtf or float('nan'):>9.3g} "
                       f"{(S if S else float('nan')):>8.2f}  {'ok' if not q_bad else '; '.join(q_bad)}")
    if not speedups:
        card.why("perf", INC, "no matching (size, machine) pairs")
        return INC, {}
    head = speedups.get(ps["headline_size"])
    rep = ps["replication"]
    if not head:
        card.p(f"  headline size '{ps['headline_size']}' not measured")
        card.why("perf", INC, f"headline size {ps['headline_size']} not measured")
        states.append(INC)
    else:
        best = {m: v[max(v)] for m, v in head.items() if v[max(v)]}
        card.p(f"  headline ({ps['headline_size']}, max common np) speedup per machine: "
               + ", ".join(f"{m}: {s:.2f}x" for m, s in best.items()))
        note = ""
        if len(best) < rep["min_machines"]:
            st = INC
            card.why("replication", st, f"measured on {len(best)} machine(s), need {rep['min_machines']}")
        elif len(best) == 1:      # allowed by the spec (Phase 1, ADR-0007 C.6 amendment), but never shown as replicated
            st, note = PASS, f" (min_machines {rep['min_machines']}): NOT REPLICATED, 1 machine only"
        else:                     # >= 2 machines measured: they must agree, whatever min_machines is
            vals = list(best.values())
            rel = (max(vals) - min(vals)) / statistics.median(vals)
            st = PASS if rel <= rep["max_rel_diff"] else FAIL
            note = f" ({len(best)} machines, disagreement {rel:.0%}, limit {rep['max_rel_diff']:.0%})"
            card.why("replication", st, f"machines disagree by {rel:.0%} > {rep['max_rel_diff']:.0%}")
        card.p(f"  replication: {st}{note}")
        states.append(st)
    return worst(*states), speedups


def comm_and_projection(card, spec, man, base):
    card.h("4. Communication per step (measured) and projection to large p (PROJECTED, ASSUMED network)")
    perf, lat, comm = man.get("perf", {}), man.get("latency", {}), man.get("comm", {})
    proj_out = {}
    T = {}
    for code in ("openfoam", "ours"):
        x_lat = 1.0
        if code in lat:
            le = model.latency_exposure(load(lat[code]["base"], base), load(lat[code]["injected"], base))
            x_lat = le["exposure"] if le["exposure"] is not None else 1.0
        geom = spec.get("codes", {}).get(code, {}).get("geometry")
        dt_man = man.get("dt", {}).get(code)
        if isinstance(comm.get(code), dict) and geom:
            # geometry-aware model (bench/model/geometry.py): comm records labelled by size, optionally long/short pairs
            try:
                cal = geometry.calibrate(geom, comm[code], spec["performance"]["sizes"], lambda p: load(p, base))
            except (ValueError, KeyError) as e:
                card.p(f"  {code}: {e}")
                continue
            c = max(cal["cs"], key=lambda c: c["n0"])
            card.p(f"  {code} @ np={c['np']} ({c['n0']:.3g} cells/rank, {c['size']}): per step {c['m0']:.1f} msgs / {c['b0']:.3g} B p2p, "
                   f"{c['k0']:.1f} collectives, {c['c0']:.1f} all-to-alls / {c['d0']:.3g} B; MPI time {c['t_mpi']:.3g}s of {c['t_step']:.3g}s")
            card.p(f"    latency exposure (measured, injected delay): {x_lat:.2f}" if code in lat else
                   "    latency exposure: not measured (assuming 1.0 = fully exposed)")
            for ch in cal["check"]:
                card.p(f"    model check {ch['size']}: p2p bytes {100 * (ch['bytes_model'] / ch['bytes_measured'] - 1):+.1f} %, "
                       f"messages {ch['msgs_model']:.0f} vs {ch['msgs_measured']:.0f} measured")
            pr = geometry.project(cal, spec, code, x_lat)
            card.p(f"    problem: {pr['boxes']['strong']:.3g} stock boxes (strong), {pr['boxes']['weak_per_rank']:.3g} per rank (weak); "
                   f"box mesh {geom['box_cells']}, decomposition {geom['decomp']}")
            card.p(geometry.fmt_table(pr))
            proj_out[code] = pr
            T[code] = (pr, dt_man or c.get("dt"))
            continue
        recs = []
        src = comm.get(code) or [r for rs in perf.get(code, {}).values() for r in (rs if isinstance(rs, list) else [rs])]
        if isinstance(src, dict):
            src = [e["long"] if isinstance(e, dict) else e for e in src.values()]
        for r in (src if isinstance(src, list) else [src]):
            recs.append(load(r, base))
        calibs = []
        for r in recs:
            try:
                calibs.append(model.calib_from_record(r))
            except (ValueError, KeyError, StopIteration) as e:
                card.p(f"  {code}: {e}")
        if not calibs:
            card.p(f"  {code}: no records with --mpicount profiles")
            continue
        c = max(calibs, key=lambda c: c["n0"])
        card.p(f"  {code} @ np={c['np']} ({c['n0']:.3g} cells/rank): per step {c['m0']:.1f} msgs / {c['b0']:.3g} B p2p, "
               f"{c['k0']:.1f} collectives, {c['c0']:.1f} all-to-alls; MPI time {c['t_mpi']:.3g}s of {c['t_step']:.3g}s")
        card.p(f"    latency exposure (measured, injected delay): {x_lat:.2f}" if code in lat else
               "    latency exposure: not measured (assuming 1.0 = fully exposed)")
        card.p("    power-law model (no codes.<code>.geometry or unlabelled comm records): strong scaling at equal cells")
        pr = model.project(calibs, spec, code, x_lat)
        proj_out[code] = pr
        T[code] = (pr, dt_man or c.get("dt"))   # manifest first, as in gate_perf: comm records are short starts
        card.p(model.fmt_table(pr))
    if "ours" in T and "openfoam" in T and T["ours"][1] and T["openfoam"][1]:
        card.p("  PROJECTED speedup (cost per unit simulated time):")
        for kind in ("strong", "weak"):
            if kind == "weak":
                # the weak ratio compares equal problems per rank only: an integer tiling inferred per code can differ (orch, #126)
                kw = [T[c][0].get("boxes", {}).get("weak_per_rank") for c in ("ours", "openfoam")]
                if None not in kw and abs(kw[0] - kw[1]) > 1e-9 * max(kw):
                    card.p(f"    weak: NOT FORMED: stock boxes per rank differ (ours {kw[0]:.3g}, openfoam {kw[1]:.3g}); "
                           "set spec projection.weak_boxes_per_rank")
                    continue
            row = []
            for ro, rf in zip(T["ours"][0][kind], T["openfoam"][0][kind]):
                s = (rf["T"] / T["openfoam"][1]) / (ro["T"] / T["ours"][1])
                row.append(f"p={ro['p']:.0e}: {s:.2f}x")
            card.p(f"    {kind}: " + ", ".join(row))
    card.p(f"  network ASSUMED: {spec['network'].get('_source')}")
    return proj_out


def score(spec, man, base):
    card = Card()
    nulls = [k for k, v in spec["accuracy"].items() if v is None] + \
            [k for k, v in spec["projection"].items() if v is None and k != "weak_cells_per_rank"]
    sh = hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()[:12]
    card.p(f"spec v{spec['spec_version']} sha256:{sh}" + (f"  (PROVISIONAL: unset {nulls})" if nulls else ""))
    a_st, bars = gate_accuracy(card, spec, man, base)
    h_st = gate_holdout(card, spec, man, base, bars)
    r_st = gate_refinement(card, spec, man, base, bars)
    p_st, speedups = gate_perf(card, spec, man, base)
    proj = comm_and_projection(card, spec, man, base)
    overall = worst(a_st, h_st, r_st, p_st)
    card.h("VERDICT")
    head = speedups.get(spec["performance"]["headline_size"], {})
    hs = ", ".join(f"{m}: {v[max(v)]:.2f}x" for m, v in head.items() if v and v[max(v)]) or "n/a"
    machines = sorted(m for m, v in head.items() if v and v[max(v)])
    replicated = len(machines) >= 2
    card.p(f"  accuracy {a_st} | holdout {h_st} | refinement {r_st} | perf+replication {p_st}")
    tag = "" if replicated else " [NOT REPLICATED: 1 machine; quote it as single-machine]"
    card.p(("  CLAIMABLE" + tag + ": measured speedup (headline size) = " + hs) if overall == PASS
           else f"  NOT CLAIMABLE ({overall}); measured speedup so far = {hs} (do not quote)")
    for r in card.reasons:
        card.p("   - " + r)
    if card.thermal:
        card.p(f"  WARN: {len(card.thermal)} thermal warning(s) in section 3 (throttling inside a series or a cool-down "
               "timeout); check the affected points' spread before quoting")
    card.data = {"thermal_warnings": card.thermal, "spec_sha": sh, "accuracy": a_st, "holdout": h_st, "refinement": r_st, "perf": p_st, "overall": overall,
                 "claimable": overall == PASS, "replicated": replicated, "machines": machines,
                 "speedups": speedups, "reasons": card.reasons,
                 "projection": proj}
    return card


# --------------------------------------------------------------------------- self test
def self_test():
    import tempfile
    spec = json.loads((ROOT / "bench" / "eval" / "spec.json").read_text())
    spec["accuracy"]["min_avg_window_eddy_turnovers"] = 20
    q = spec["accuracy"]["quantities"]
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)

        def errs(name, ours_eps, sigma, re=394.0, win=30.0):
            runs = {"OF": {**{k: 0.05 for k in q}, "Re_tau": 380.0, "avg_window_eddy_turnovers": 30.0},
                    "ours": {**{k: ours_eps for k in q}, "Re_tau": re, "avg_window_eddy_turnovers": win,
                             "sigma": {k: sigma for k in q}}}
            (td / name).write_text(json.dumps({"runs": runs}))

        def rec(name, machine, t_ours, dt, cells, k0):
            r = model.synthetic_record(name, 4, cells, t_ours, m0=6, b0=1e5, k0=k0)
            r["machine"] = machine
            pt = r["points"][0]
            pt.update(median_wall_s=t_ours * 100, spread_pct=2.0, runs=[{}] * 5)
            pt["median_run"]["dt"] = dt
            (td / name).write_text(json.dumps(r))

        errs("acc.json", 0.04, 0.002)
        errs("h590.json", 0.055, 0.002, re=588.0)

        def refined(name, eps, sigma, re=395.0, win=30.0):
            (td / name).write_text(json.dumps({"runs": {"refined": {**{k: eps for k in q}, "Re_tau": re,
                                                                     "avg_window_eddy_turnovers": win,
                                                                     "sigma": {k: sigma for k in q}}}}))
        refined("ref.json", 0.043, 0.002)          # +0.003 <= 2 * hypot(0.002, 0.002) = 0.0057: not significantly worse
        g = {"grid.nx": "40  (grid file)", "grid.ny": "50  (grid file)", "grid.nz": "60  (grid file)"}   # as run.json writes them
        (td / "cfg_ref.json").write_text(json.dumps({"config": {"case.nu": "2e-5", "sgs.cs": "0.1", "grid.nx": "60",
                                                                "grid.ny": "76", "grid.nz": "90"}}))
        (td / "cfg_main.json").write_text(json.dumps({"config": {"case.nu": "2e-5", "sgs.cs": "0.1", **g}}))
        (td / "cfg_590.json").write_text(json.dumps({"config": {"case.nu": "1.3e-5", "sgs.cs": "0.1"}}))
        (td / "cfg_590_bad.json").write_text(json.dumps({"config": {"case.nu": "1.3e-5", "sgs.cs": "0.12"}}))
        for m in ("lapA", "lapB"):
            rec(f"o_{m}.json", m, 2e-3, 0.004, 9.6e5, 3)
            rec(f"f_{m}.json", m, 4e-2, 0.2, 9.6e5, 300)
        man = {"accuracy": {"file": str(td / "acc.json")},
               "holdout": {"chan590": {"file": str(td / "h590.json")}},
               "configs": {"main": str(td / "cfg_main.json"), "holdout_chan590": str(td / "cfg_590.json")},
               "refinement": {"file": str(td / "ref.json"), "config": str(td / "cfg_ref.json")},
               "perf": {"ours": {"x16": [str(td / "o_lapA.json"), str(td / "o_lapB.json")]},
                        "openfoam": {"x16": [str(td / "f_lapA.json"), str(td / "f_lapB.json")]}}}
        c = score(spec, man, td)
        assert c.data["claimable"] and c.data["replicated"], "\n".join(c.lines)
        s = c.data["speedups"]["x16"]["lapA"][4]
        assert abs(s - (4e-2 / 0.2) / (2e-3 / 0.004)) < 1e-9, s          # = 0.4: OF takes 50x larger steps
        # thermal state (#127, state.txt next to each record): shown in section 3; a throttle count that rises inside a series or
        # a cool-down TIMEOUT prints a WARN (and one line under the verdict); gates and verdict never change
        def state(t0, t1, timeout=False):
            (td / "state.txt").write_text(
                ("cool-down <= 50 C: TIMEOUT after 600 s, series runs anyway (ours-x16)\n" if timeout else
                 "cool-down <= 50 C: ok after 0 s (ours-x16)\n") +
                f"state ours-x16-start 2026-12-13T12:00:00Z load 0.1 governor performance cpu0-3_MHz 800 pkg_C 40 pkg_throttle_count {t0}\n"
                f"state ours-x16-end 2026-12-13T12:05:00Z load 4.0 governor performance cpu0-3_MHz 4000 pkg_C 80 pkg_throttle_count {t1}\n")
        state(3, 3)
        c5 = score(spec, man, td)
        assert c5.data["claimable"] and not c5.data["thermal_warnings"], c5.data
        assert any("thermal ours: ours-x16: pkg 40 -> 80 C, throttle count 3 -> 3" in x for x in c5.lines), c5.lines
        state(3, 7)
        c6 = score(spec, man, td)
        assert c6.data["claimable"] and c6.data["thermal_warnings"] and all("rose 3 -> 7" in w for w in c6.data["thermal_warnings"])
        assert any(x.startswith("    WARN thermal ours:") for x in c6.lines) and any(x.startswith("  WARN:") for x in c6.lines)
        state(3, 3, timeout=True)
        c7 = score(spec, man, td)
        assert c7.data["claimable"] and all("TIMEOUT" in w for w in c7.data["thermal_warnings"]), c7.data["thermal_warnings"]
        state("n/a", "n/a")                                               # no throttle counter on this machine: no WARN
        assert not score(spec, man, td).data["thermal_warnings"]
        (td / "state.txt").unlink()
        # retuned SGS constant on the hold-out -> not claimable
        man["configs"]["holdout_chan590"] = str(td / "cfg_590_bad.json")
        assert not score(spec, man, td).data["claimable"]
        man["configs"]["holdout_chan590"] = str(td / "cfg_590.json")
        # refinement (gate 10): significantly worse on the refined mesh -> fail; refined in only some directions -> fail;
        # a changed model constant on the refined run -> fail; no refined evidence -> incomplete
        if spec.get("refinement"):
            refined("ref.json", 0.047, 0.002)      # +0.007 > 0.0057
            assert score(spec, man, td).data["refinement"] == FAIL
            # A-062 (B3): the same +0.007 with a noisier refined run (k*sigma_comb 0.013 > slack 0.01) used to PASS: now INCOMPLETE;
            # a refined run that improves passes however noisy
            refined("ref.json", 0.047, 0.006)
            assert score(spec, man, td).data["refinement"] == INC
            refined("ref.json", 0.035, 0.006)
            assert score(spec, man, td).data["refinement"] == PASS
            refined("ref.json", 0.043, 0.002)
            (td / "cfg_ref_z.json").write_text(json.dumps({"config": {"case.nu": "2e-5", "sgs.cs": "0.1", **g, "grid.nz": "90"}}))
            man["refinement"]["config"] = str(td / "cfg_ref_z.json")
            assert score(spec, man, td).data["refinement"] == FAIL
            (td / "cfg_ref_cs.json").write_text(json.dumps({"config": {"case.nu": "2e-5", "sgs.cs": "0.12", "grid.nx": "60",
                                                                        "grid.ny": "76", "grid.nz": "90"}}))
            man["refinement"]["config"] = str(td / "cfg_ref_cs.json")
            assert score(spec, man, td).data["refinement"] == FAIL
            man["refinement"]["config"] = str(td / "cfg_ref.json")
            r = man.pop("refinement")
            assert score(spec, man, td).data["refinement"] == INC
            man["refinement"] = r
            assert score(spec, man, td).data["claimable"]
        # A-062 (B4): Re_tau and the averaging window on the hold-out and the refined run too. The 395 bar here is
        # (|380 - 395| + 0.01 * 395) / 395 = 4.8 %: a hold-out at 590 x 1.06 fails, one at 590 x 1.04 passes; a refined run at
        # 395 x 0.94 fails; a hold-out or refined window below the minimum fails
        errs("h590.json", 0.055, 0.002, re=590 * 1.06)
        assert score(spec, man, td).data["holdout"] == FAIL
        errs("h590.json", 0.055, 0.002, re=590 * 1.04)
        assert score(spec, man, td).data["holdout"] == PASS
        errs("h590.json", 0.055, 0.002, re=588.0, win=19.0)
        assert score(spec, man, td).data["holdout"] == FAIL
        errs("h590.json", 0.055, 0.002, re=588.0)
        if spec.get("refinement"):
            refined("ref.json", 0.043, 0.002, re=395 * 0.94)
            assert score(spec, man, td).data["refinement"] == FAIL
            refined("ref.json", 0.043, 0.002, win=19.0)
            assert score(spec, man, td).data["refinement"] == FAIL
            refined("ref.json", 0.043, 0.002)
        assert score(spec, man, td).data["claimable"]
        # A-062 (B5): the spread is taken on time_per_step_s (what the speedup uses), not wall_s: runs whose wall_s differ by 1 %
        # but whose time per step differs by 8 % fail; the converse passes
        rr = json.loads((td / "o_lapA.json").read_text())
        pt0 = rr["points"][0]
        pt0["runs"] = [{"wall_s": 1.0 + 0.0025 * i, "time_per_step_s": 2e-3 * (1 + 0.02 * i)} for i in range(5)]
        (td / "o_lapA.json").write_text(json.dumps(rr))
        assert score(spec, man, td).data["perf"] == FAIL
        pt0["runs"] = [{"wall_s": 1.0 + 0.02 * i, "time_per_step_s": 2e-3 * (1 + 0.0025 * i)} for i in range(5)]
        pt0["spread_pct"] = 8.0
        (td / "o_lapA.json").write_text(json.dumps(rr))
        assert score(spec, man, td).data["perf"] == PASS
        rec("o_lapA.json", "lapA", 2e-3, 0.004, 9.6e5, 3)
        # A-062 (B6): a manifest path written as ~/... (registered manifests redact the home directory) resolves
        home = Path.home()
        if str(td).startswith(str(home) + "/"):
            man2 = json.loads(json.dumps(man))
            man2["accuracy"]["file"] = "~/" + str((td / "acc.json").relative_to(home))
            assert score(spec, man2, td).data["accuracy"] == PASS
        assert resolve("~/x.json", td) == home / "x.json"
        # passing only by noise: eps below bar but eps + 2 sigma above it -> fail
        errs("acc.json", 0.055, 0.004)
        assert score(spec, man, td).data["accuracy"] == FAIL
        errs("acc.json", 0.04, 0.002)
        # 'comm' records (mpicount profiles taken separately from the timing runs) feed the projection, not the perf gates
        man["comm"] = {"ours": [str(td / "o_lapA.json")], "openfoam": [str(td / "f_lapA.json")]}
        d = score(spec, man, td).data
        assert d["claimable"] and set(d["projection"]) == {"ours", "openfoam"}, d
        man.pop("comm")
        # geometry model: comm records labelled by size; cells must match the spec's box mesh; strong = same physical problem
        bo, bf = (spec["codes"][c]["geometry"]["box_cells"] for c in ("ours", "openfoam"))   # x16 = 4 x 4 boxes
        # A-072: ours' records carry their all-reduces (a0), which the spec's pressure.structure.k0 "global" needs
        go = geometry._synthetic("go", 4, (4 * bo[0], bo[1], 4 * bo[2]), 0.24, 5.9e6, 50, 4, 12, 2.3e7, a0=4.0)
        gf = geometry._synthetic("gf", 4, (4 * bf[0], bf[1], 4 * bf[2]), 1.25, 3.2e7, 2400, 414)
        go["points"][0]["median_run"]["dt"] = 0.31                        # a short laminar start: not the scorecard dt
        (td / "go.json").write_text(json.dumps(go))
        (td / "gf.json").write_text(json.dumps(gf))
        man["comm"] = {"ours": {"x16": str(td / "go.json")}, "openfoam": {"x16": str(td / "gf.json")}}
        man["dt"] = {"ours": 0.27, "openfoam": 0.2}
        c2 = score(spec, man, td)
        pr = c2.data["projection"]
        ratio = (bo[0] * bo[1] * bo[2]) / (bf[0] * bf[1] * bf[2])          # each code's own validated mesh per box
        assert "boxes" in pr["ours"] and abs(pr["ours"]["strong"][0]["n_per_rank"] / pr["openfoam"]["strong"][0]["n_per_rank"] - ratio) < 1e-9
        line = next(x for x in c2.lines if x.strip().startswith("weak: p="))
        s_w = (pr["openfoam"]["weak"][0]["T"] / 0.2) / (pr["ours"]["weak"][0]["T"] / 0.27)
        assert f"{s_w:.2f}x" in line, (line, s_w)                         # manifest dt wins over the record's
        # weak boxes per rank must match: ours inferred from x16 (a 4 x 4 tiling) on 2 ranks (8 per rank), openfoam from x16 on 4
        # (4 per rank); both pass the tiling guard, so only the equality check stops the weak ratio (spec key absent, as before #128)
        g16 = geometry._synthetic("g16", 2, (4 * bo[0], bo[1], 4 * bo[2]), 0.24, 5.9e6, 50, 4, 12, 2.3e7, a0=4.0)
        (td / "g16.json").write_text(json.dumps(g16))
        man["comm"]["ours"] = {"x16": str(td / "g16.json")}
        sp_nokey = json.loads(json.dumps(spec)); sp_nokey["projection"].pop("weak_boxes_per_rank", None)
        c4 = score(sp_nokey, man, td)
        p4 = c4.data["projection"]
        assert p4["ours"]["boxes"]["weak_per_rank"] == 8 and p4["openfoam"]["boxes"]["weak_per_rank"] == 4, p4
        assert any("weak: NOT FORMED" in x for x in c4.lines) and not any(x.strip().startswith("weak: p=") for x in c4.lines), c4.lines
        assert any(x.strip().startswith("strong: p=") for x in c4.lines), c4.lines
        man["comm"]["ours"] = {"x16": str(td / "go.json")}
        gbad = geometry._synthetic("gb", 4, (160, 50, 120), 0.24, 1, 1, 1)
        (td / "gb.json").write_text(json.dumps(gbad))
        man["comm"]["ours"] = {"x16": str(td / "gb.json")}                 # OpenFOAM's mesh passed off as ours
        c3 = score(spec, man, td)
        assert "ours" not in c3.data["projection"] and any("box_cells" in x for x in c3.lines), c3.lines
        man.pop("comm")
        man.pop("dt")
        # replication (ADR-0007 C.6): two machines that disagree by more than max_rel_diff fail whatever min_machines is
        rec("o_lapB.json", "lapB", 2e-3 * 1.5, 0.004, 9.6e5, 3)
        man["perf"]["ours"]["x16"] = [str(td / "o_lapA.json"), str(td / "o_lapB.json")]
        for mm in (1, 2):
            sp = json.loads(json.dumps(spec))
            sp["performance"]["replication"]["min_machines"] = mm
            d = score(sp, man, td).data
            assert d["perf"] == FAIL and not d["claimable"], (mm, d)
        rec("o_lapB.json", "lapB", 2e-3, 0.004, 9.6e5, 3)
        # one machine: incomplete under min_machines 2; claimable but labelled NOT REPLICATED under min_machines 1
        man["perf"] = {"ours": {"x16": [str(td / "o_lapA.json")]}, "openfoam": {"x16": [str(td / "f_lapA.json")]}}
        for mm in (1, 2):
            sp = json.loads(json.dumps(spec))
            sp["performance"]["replication"]["min_machines"] = mm
            c1 = score(sp, man, td)
            d = c1.data
            if mm == 2:
                assert d["perf"] == INC and not d["claimable"], d
            else:
                assert d["perf"] == PASS and d["claimable"] and not d["replicated"] and d["machines"] == ["lapA"], d
                assert any("CLAIMABLE [NOT REPLICATED" in x for x in c1.lines) and \
                    any("NOT REPLICATED, 1 machine only" in x for x in c1.lines), c1.lines
        print("\n".join(c.lines))
    geometry.self_test()     # CI runs score.py --self-test only (adding a workflow step needs the workflow token scope)
    print("\nscore.py self-test: passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--spec", default=str(ROOT / "bench" / "eval" / "spec.json"))
    ap.add_argument("--manifest")
    ap.add_argument("--json", help="write the machine-readable verdict here")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        self_test()
        return 0
    if not a.manifest:
        ap.error("--manifest required")
    spec = json.loads(Path(a.spec).read_text())
    man_path = Path(a.manifest)
    card = score(spec, json.loads(man_path.read_text()), man_path.parent)
    print("\n".join(card.lines))
    if a.json:
        Path(a.json).write_text(json.dumps(card.data, indent=2, default=str))
    return 0 if card.data["claimable"] else 2


if __name__ == "__main__":
    sys.exit(main())

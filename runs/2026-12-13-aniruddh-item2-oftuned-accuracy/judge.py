#!/usr/bin/env python3
"""ITEM 2 (c)/(d): judge the tuned-OpenFOAM accuracy candidates against stock pimpleFoam, by the pre-registered rule and the two
sensitivities of the 20:57 UTC amendment (sent to orch before any accuracy result).

errors.json for every profile set is recomputed here with the same compare.py (main's), from profile.csv + the two halves:
stock = o007-of-consistent's profiles (coord record), candidates = job 457's to_profile.py output.

  primary : eps_q(c) + k sigma_q(c) <= eps_q(stock) + slack for all 5 q (k 2, slack 0.01: the spec's gate, as score.py applies it to ours)
  S1      : eps_q(c) <= eps_q(stock) + k sigma_q(c) for all 5 q (the A-009 precedent, one-sided)
  S2      : eps_q(c) <= eps_q(stock) + slack for all 5 q (point estimate)
  Re_tau  : every rule uses score.py's: |Re_tau(c) - 395| <= |Re_tau(stock) - 395| + re_tau_slack_rel * 395

Usage: python3 results/oftuned/judge.py STOCK_PROF_DIR LABEL=PROF_DIR [LABEL=PROF_DIR ...] --out DIR
"""
import argparse, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = json.loads(subprocess.run(["git", "-C", str(ROOT), "show", "main:bench/eval/spec.json"], capture_output=True, text=True,
                                 check=True).stdout)
ACC, CASE = SPEC["accuracy"], SPEC["case"]
Q, K, SLACK = ACC["quantities"], ACC["uncertainty_k"], ACC["slack"]


def errors(label, prof, out):
    od = out / f"cmp-{label}"
    subprocess.run([sys.executable, str(ROOT / "cases/channel395/validate/compare.py"), "--sim", str(prof / "profile.csv"), "--label", label,
                    "--halves", label, str(prof / "profile_h1.csv"), str(prof / "profile_h2.csv"), "--out", str(od)],
                   check=True, capture_output=True, text=True)
    return json.loads((od / "errors.json").read_text())["runs"][label]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stock")
    ap.add_argument("cands", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    of = errors("stock", Path(a.stock), out)
    re_bar = abs(of["Re_tau"] - CASE["re_tau"]) + ACC["re_tau_slack_rel"] * CASE["re_tau"]
    lines = [f"stock: " + ", ".join(f"{q} {of[q]:.4f}±{of['sigma'][q]:.4f}" for q in Q) + f", Re_tau {of['Re_tau']:.2f} "
             f"(window {of['avg_window_eddy_turnovers']:.1f} eddy turnovers)",
             f"Re_tau rule: |Re_tau - {CASE['re_tau']}| <= {re_bar:.2f}, i.e. Re_tau >= {CASE['re_tau'] - re_bar:.2f}", ""]
    res = {"stock": of, "rules": {}}
    for c in a.cands:
        lab, d = c.split("=", 1)
        e = errors(lab, Path(d), out)
        re_ok = abs(e["Re_tau"] - CASE["re_tau"]) <= re_bar
        win_ok = e["avg_window_eddy_turnovers"] >= ACC["min_avg_window_eddy_turnovers"]
        r = {}
        for rule in ("primary", "S1", "S2"):
            fails = []
            for q in Q:
                eps, sig, bar = e[q], e["sigma"][q], of[q]
                lhs, rhs = {"primary": (eps + K * sig, bar + SLACK), "S1": (eps, bar + K * sig), "S2": (eps, bar + SLACK)}[rule]
                if lhs > rhs: fails.append(f"{q} {lhs:.4f} > {rhs:.4f}")
            if not re_ok: fails.append(f"Re_tau {e['Re_tau']:.2f}")
            if not win_ok: fails.append(f"window {e['avg_window_eddy_turnovers']:.1f} < {ACC['min_avg_window_eddy_turnovers']}")
            r[rule] = {"pass": not fails, "fails": fails}
        res["rules"][lab] = {"errors": e, **r}
        lines.append(f"{lab}: " + ", ".join(f"{q} {e[q]:.4f}±{e['sigma'][q]:.4f}" for q in Q) + f", Re_tau {e['Re_tau']:.2f}, "
                     f"window {e['avg_window_eddy_turnovers']:.1f}")
        for rule in ("primary", "S1", "S2"):
            lines.append(f"    {rule:7s} {'PASS' if r[rule]['pass'] else 'FAIL'}" + (f"  ({'; '.join(r[rule]['fails'])})" if r[rule]['fails'] else ""))
    (out / "judge.json").write_text(json.dumps(res, indent=1))
    (out / "judge.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

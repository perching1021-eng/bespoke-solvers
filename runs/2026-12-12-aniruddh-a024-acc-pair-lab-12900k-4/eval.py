#!/usr/bin/env python3
"""A-012 accuracy A/B (copy of results/o016/eval.py): each poisson.solver=mg run against the 'all' run o009-ours-60x76x90-v1 (same restart, window, dt policy).
Criteria (task O-016): every eps_q within 2 sigma_comb of the 'all' run, AND the ADR-0003 gate passes (eps_q + k sigma_q <= eps_q(OF) + slack,
Re_tau error within the OF error + 1 %), with OF = the scorecard-v2 bar (results/eval/o014-ref2-check/acc/errors.json).
Usage (repo root): python3 results/o016/eval.py RUNDIR...   e.g. results/o016/m2/ab-previous. Writes RUNDIR/errors.json and
results/a024/eval.md. A same-build 'all' rerun passed as a RUNDIR shows the run-to-run (chaotic) spread between two 'all' runs."""
import json, math, subprocess, sys
from pathlib import Path

ROOT = Path.cwd()
spec = json.loads((ROOT / "bench/eval/spec.json").read_text())
acc = spec["accuracy"]; Q = acc["quantities"]; k = acc["uncertainty_k"]
ref = json.loads((ROOT / ".collab/coord/runs/2026-12-12-aniruddh-o009-ours-60x76x90-v1/errors.json").read_text())["runs"]["sim"]
of = json.loads((ROOT / "results/eval/o014-ref2-check/acc/errors.json").read_text())["runs"]["OF"]
bars = {q: of[q] + acc["slack"] for q in Q}
re_bar = abs(of["Re_tau"] - spec["case"]["re_tau"]) + acc["re_tau_slack_rel"] * spec["case"]["re_tau"]
out = []
for arg in sys.argv[1:]:
    d = Path(arg).resolve(); name = d.name
    ej = d / "errors.json"
    subprocess.run([sys.executable, "cases/channel395/validate/compare.py", "--sim", str(d / "profile.csv"), "--label", name,
                    "--halves", name, str(d / "profile_h1.csv"), str(d / "profile_h2.csv"), "--out", str(ej)],
                   check=True, stdout=open(d / "compare.stdout", "w"))
    if ej.is_dir():   # compare.py writes <out>/errors.json
        ej = ej / "errors.json"
    e = json.loads(ej.read_text())["runs"][name]
    rows, ok_ab, ok_gate = [], True, True
    for q in Q:
        s_c = math.hypot(e["sigma"][q], ref["sigma"][q]); dq = e[q] - ref[q]
        ab = abs(dq) <= k * s_c; g = e[q] + k * e["sigma"][q] <= bars[q]
        ok_ab &= ab; ok_gate &= g
        rows.append(f"| {q} | {ref[q]:.4f}±{ref['sigma'][q]:.4f} | {e[q]:.4f}±{e['sigma'][q]:.4f} | {dq:+.4f} | {k * s_c:.4f} | "
                    f"{'yes' if ab else '**no**'} | {e[q] + k * e['sigma'][q]:.4f} ≤ {bars[q]:.4f} {'pass' if g else '**FAIL**'} |")
    re_err = abs(e["Re_tau"] - spec["case"]["re_tau"]); re_ok = re_err <= re_bar; ok_gate &= re_ok
    m = e.get("meta", {})
    txt = (f"### {name}\n\n| q | `all` (o009-ours-60x76x90-v1) | this run ({name}) | change | $2\\sigma_\\text{{comb}}$ | within? | ADR-0003: "
           f"$\\varepsilon + 2\\sigma \\le$ bar |\n|---|---|---|---|---|---|---|\n" + "\n".join(rows) +
           f"\n\n$\\mathrm{{Re}}_\\tau$: {e['Re_tau']:.1f} (`all` {ref['Re_tau']:.1f}); error {re_err:.1f} ≤ {re_bar:.1f}: {'pass' if re_ok else 'FAIL'}. "
           f"$u'^+$ peak {e['urms+_peak']:.3f} at $y^+$ {e['urms+_peak_y+']:.1f} (`all` {ref['urms+_peak']:.3f} at {ref['urms+_peak_y+']:.1f}). "
           f"Window: {m.get('averaging', '?')}; {e.get('avg_window_eddy_turnovers', float('nan')):.1f} turnovers.\n\n"
           f"**A/B within $2\\sigma_\\text{{comb}}$ on every quantity: {'YES' if ok_ab else 'NO'}. ADR-0003 gate: {'PASS' if ok_gate else 'FAIL'}.**\n")
    out.append(txt); print(txt)
(ROOT / "results/a024/eval.md").write_text("\n".join(out))

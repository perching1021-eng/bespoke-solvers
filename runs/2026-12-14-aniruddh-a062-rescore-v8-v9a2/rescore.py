#!/usr/bin/env python3
"""A-062: re-score scorecard-v8-ofhyg and scorecard-v9-d1-levers-ofhyg-a2 on the same records (no new runs).
  old:      main's score.py (results/wt-rescore-main) on the registered manifest (paths expanded) and the registered errors.json
  new-acc:  the branch's score.py (B4, B5, B6) on the registered errors.json (old sigma)
  new:      the branch's score.py on errors.json recomputed by the branch's compare.py (B1: each half in its own wall units),
            from the same profile files and the same compare.py arguments as the registered card
"""
import json, os, shlex, subprocess, sys
from pathlib import Path
R = Path.home() / "bespoke-solvers"
OUT = R / "results/rescore"
CARDS = {"v8-ofhyg": R / ".collab/coord/runs/2026-12-14-aniruddh-scorecard-v8-ofhyg/manifest.json",
         "v9a2": R / ".collab/coord/runs/2026-12-14-aniruddh-scorecard-v9-d1-levers-ofhyg-a2/manifest.json"}
REG = {"v8-ofhyg": None, "v9a2": R / ".collab/coord/runs/2026-12-14-aniruddh-scorecard-v9-d1-levers-ofhyg-a2"}


def expand(o):
    if isinstance(o, str):
        if o.startswith("~"):
            return os.path.expanduser(o)
        if o.startswith("results/") and (R / o).exists():   # repo-relative (main's score.py would resolve it against its own root)
            return str(R / o)
        return o
    if isinstance(o, list):
        return [expand(x) for x in o]
    if isinstance(o, dict):
        return {k: expand(v) for k, v in o.items()}
    return o


def errfile(card, man, key):   # the registered errors.json of acc / ref / h590
    f = man["accuracy"]["file"] if key == "acc" else man["refinement"]["file"] if key == "ref" else man["holdout"]["chan590"]["file"]
    p = Path(os.path.expanduser(f))
    if not p.is_absolute():
        p = REG[card] / f
    return p


def compare_cmd(errs_path):
    line = (errs_path.parent / "stdout.txt").read_text().splitlines()[0]
    args = [os.path.expanduser(a) for a in shlex.split(line)][2:]   # drop python, compare.py
    i = args.index("--out")
    return args[:i] + args[i + 2:]


def score(score_py, man, tag):
    mp = OUT / f"{tag}-manifest.json"
    mp.write_text(json.dumps(man, indent=1))
    jp = OUT / f"{tag}-card.json"
    p = subprocess.run([sys.executable, str(score_py), "--manifest", str(mp), "--spec", str(R / "bench/eval/spec.json"), "--json", str(jp)],
                       capture_output=True, text=True)
    (OUT / f"{tag}-card.txt").write_text(p.stdout + p.stderr)
    return json.loads(jp.read_text()) if jp.exists() else {"error": p.stderr[-800:]}


for card, mpath in CARDS.items():
    man = expand(json.loads(mpath.read_text()))
    for key in ("acc", "ref", "h590"):
        e = errfile(card, man, key)
        if key == "acc": man["accuracy"]["file"] = str(e)
        elif key == "ref": man["refinement"]["file"] = str(e)
        else: man["holdout"]["chan590"]["file"] = str(e)
    old = score(R / "results/wt-rescore-main/bench/score.py", man, f"{card}-old")
    newacc = score(R / "bench/score.py", man, f"{card}-newscore-oldsigma")
    man2 = json.loads(json.dumps(man))
    for key in ("acc", "ref", "h590"):
        e = errfile(card, man, key)
        od = OUT / card / key
        od.mkdir(parents=True, exist_ok=True)
        p = subprocess.run([sys.executable, str(R / "cases/channel395/validate/compare.py"), "--out", str(od), *compare_cmd(e)],
                           capture_output=True, text=True)
        (od / "stdout.txt").write_text(p.stdout + p.stderr)
        if key == "acc": man2["accuracy"]["file"] = str(od / "errors.json")
        elif key == "ref": man2["refinement"]["file"] = str(od / "errors.json")
        else: man2["holdout"]["chan590"]["file"] = str(od / "errors.json")
    new = score(R / "bench/score.py", man2, f"{card}-new")
    for tag, c in (("old (main score.py, registered errors)", old), ("new score.py, registered errors", newacc), ("new score.py + new compare.py", new)):
        if "error" in c:
            print(f"{card} {tag}: ERROR {c['error']}")
            continue
        print(f"{card} {tag}: overall {c['overall']} claimable {c['claimable']} | accuracy {c['accuracy']} holdout {c['holdout']} "
              f"refinement {c['refinement']} perf {c['perf']} | x16 {json.dumps(c['speedups'].get('x16'))[:200]}")

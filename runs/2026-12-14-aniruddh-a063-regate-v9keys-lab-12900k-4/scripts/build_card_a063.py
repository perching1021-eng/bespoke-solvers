#!/usr/bin/env python3
"""A-063 re-gate (copy of build_manifest_v9a2.py; CONF, OUT, SPEC and _doc changed). Original docstring: Scorecard v9 attempt 2 = scorecard-v9-d1-levers-ofhyg-a2 (Aniruddh ~07:05 UTC 14 Dec via orch 20261214T070918Z: "diagnose first, then
re-time all sizes for both codes on both machines with the fix"; final attempt). The same gates (records 488-490, unchanged), keys, build
(c87748cd), steps and score.py/spec (559e65a1eaf3) as attempt 1 (results/v9/build_manifest_v9.py, copied with only the timing inputs and the
notes changed). Timing = Phase B only (prereg results/v9a2/prereg-phaseB.md, sent to orch before any Phase B run): both codes' series on
lab-4 and lab-2 with Phase A's fixes (ASLR off via setarch -R; 60 s triad pre-burn before every repeat), fetched to
results/v9a2/phaseB/{m4,m2}. Nothing from attempt 1's timing is used.
Run from the repo root: python3 results/v9a2/build_manifest_v9a2.py"""
import hashlib, json, subprocess, sys
from pathlib import Path
ROOT = Path.cwd(); R = ROOT / "results"; OUT = R / "eval" / "a063-regate-v9keys"; CMP = ROOT / "cases/channel395/validate/compare.py"
OF = R / "o007/consistent-prof"; CONF = R / "a063/conf"; SPEC = ROOT / "bench/eval/spec.json"
B, F, H = CONF / "D1-395b", CONF / "D1-395r", CONF / "D1-590"
VARIANT = "v9a2"
M4, M2 = "aniruddh-lab-12900k-4", "aniruddh-lab-12900k-2"
PERFS = {M4: R / "v9a2" / "phaseB" / "m4" / f"perf-{M4}-m60x50x48-{VARIANT}", M2: R / "v9a2" / "phaseB" / "m2" / f"perf-{M2}-m60x50x48-{VARIANT}"}
OFSER = PERFS   # both codes' series come from the same Phase B job per machine
def ours_dir(m, s):
    return PERFS[m]
spec = json.loads(SPEC.read_text())
sha = hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()[:12]
assert sha == "559e65a1eaf3", sha
def face(d):
    f = [d / f"profile_face{s}.csv" for s in ("", "_h1", "_h2")]
    if not all(x.exists() for x in f): sys.exit(f"missing face-statistic files in {d}")
    return f
def compare(out, sims, halves, re_target=None):
    cmd = [sys.executable, str(CMP), "--out", str(out)]
    for lab, f in sims: cmd += ["--sim", str(f), "--label", lab]
    for lab, (h1, h2) in halves: cmd += ["--halves", lab, str(h1), str(h2)]
    if re_target: cmd += ["--re-target", str(re_target), "--ref", str(ROOT / "cases/channel395/reference/data-590")]
    out.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    (out / "stdout.txt").write_text(" ".join(cmd) + "\n" + r.stdout + r.stderr)
    if r.returncode: sys.exit(f"compare failed: {out}\n{r.stderr[-2000:]}")
fb, fr, fh = face(B), face(F), face(H)
compare(OUT / "acc", [("ours", fb[0]), ("OF", OF / "profile.csv")], [("ours", fb[1:]), ("OF", (OF / "profile_h1.csv", OF / "profile_h2.csv"))])
compare(OUT / "ref", [("sim", fr[0])], [("sim", fr[1:])])
compare(OUT / "h590", [("sim", fh[0])], [("sim", fh[1:])], re_target=590)
dt = json.loads((B / "run.json").read_text())["results"]["dt"]
gits = {d.name: json.loads((d / "run.json").read_text())["git"] for d in (B, F, H)}
keys = {d.name: {k: json.loads((d / "run.json").read_text())["results"].get(k) for k in
                 ("momentum_reciprocal", "projection_reciprocal", "momentum_tendency_fp32", "momentum_fused_stage")} for d in (B, F, H)}
grids, perf_git, perf_keys, steps = [], set(), set(), set()
for m, PERF in PERFS.items():
    for s in ("stock", "x4", "x16"):
        for n in (1, 2, 4):
            f = ours_dir(m, s) / f"ours-{s}" / "runs" / f"np{n}-t1-r0" / "run.json"
            if not f.exists(): grids.append(f"{m} {s} np{n} ?"); continue
            d = json.loads(f.read_text()); perf_git.add(d["git"]); steps.add((m, s, d["results"].get("steps")))
            perf_keys.add(tuple(d["results"].get(k) for k in ("momentum_reciprocal", "projection_reciprocal", "momentum_tendency_fp32", "momentum_fused_stage")))
            grids.append(f"{m} {s} np{n} {d['results']['process_grid']} (span {float(d['results'].get('mg_span_ratio', 'nan')):.2f}, "
                         f"{d['results'].get('poisson_mg_precision', '?')})")
perf_git = ",".join(sorted(perf_git)) or "?"
steps_note = ", ".join(f"{m} {s} {n}" for m, s, n in sorted(steps))
ctl = {m: (PERFS[m].parent / "ofctl-verdict.txt").read_text().strip() if (PERFS[m].parent / "ofctl-verdict.txt").exists() else "MISSING"
       for m in PERFS}
man = {
  "_doc": ("Scorecard v9 (Aniruddh via orch 04:11 UTC 14 Dec): D1 (60x50x48 per box, cell ratio 2.40) with the merged levers "
           "momentum.reciprocal (default on, A-049) + projection.reciprocal (A-050) + momentum.tendency_fp32 (A-046) + momentum.fused_stage (A-051); "
           "main's defaults otherwise (poisson.mg_e1_fp32 on, A-053; poisson.mg_fp64_shift 2^-16, A-054). Excluded: A-052, A-041/042/043, anything "
           "unmerged. Solver = c87748cd (v9 preview: main 7b08f1a2 + #168 + #170 + #175); tree rule PASS: main 33c18d0b's solvers/ equals it, "
           "bench/cases differ only by #152 spec and #167 (unset here). Keys: poisson.solver=mg, mg_guess=zero, mg_tol=0, mg_max_cycles=2, "
           "mg_precision=mixed, time.cfl=1.0, the 4 lever keys true, run.dims auto with the node alpha/beta for timing. STATISTIC: face. "
           f"Gates: the confirmation realisation run.noise 0.32 (drawn 04:24:55Z): accuracy = {B.name} 60x50x48 (lab-2 job 488) vs "
           f"o007-of-consistent; refinement = {F.name} 90x76x72 (job 489); hold-out = {H.name} 590 on 90x76x72 (job 490); builds {gits}; "
           f"lever keys recorded {keys}. Jobs 483/484 failed in spin-up on #170's multi-line restart.txt (harness parse; no statistics) and "
           f"were re-queued as 488-490. dt.ours = results.dt (window mean) of the confirmation base run ({dt:.9g}); dt.openfoam stock 0.2. "
           "TIMING = v9 ATTEMPT 2, PHASE B (the final re-time). DISCLOSURES: "
           "(1) Attempt 1 (scorecard-v9-d1-levers-ofhyg, registered) was NOT CLAIMABLE: ours' spread 11.5 % at lab-4 stock np 4 (two speed groups: "
           "the RAPL PL1 65 W budget, 28 s window) and 5.5 % at lab-2 x4 np 1 (one slow repeat at an unchanged clock); its 11.17x/11.07x were never quotable. "
           "(2) Aniruddh overrode the pre-registered 'no second re-time' rule (~07:05 UTC 14 Dec, via orch): diagnose first, then re-time all sizes, "
           "both codes, both machines, final attempt. "
           "(3) Phase A diagnostic (records v9a2-phasea-layout-lab-12900k-2, v9a2-phasea-power-lab-12900k-4; prereg sent before any arm): layout arms "
           "ours x4 np 1 x10 on lab-2: A1 baseline 5.16 %, A2 ASLR off 0.31 % (clean), A3 THP off 0.54 % (an A1 replicate only, by orch's amendment "
           "07:30:50 UTC, sent before anyone had read A2/A3; I read them at 07:35 and the amendment at 07:36); power arms ours stock np 4 x10 on lab-4: "
           "P1 back to back 8.93 % (split), P2 per-repeat cool-down 3.16 %, P3 60 s pre-burn 1.67 % (clean). Rule -> layout A2, power P3. Caveats: "
           "the ASLR causal evidence is weak (1 slow repeat in 20 with ASLR on vs 0 in 10 off); the memory-bound triad burn does not drain the "
           "turbo budget (runs ~4.9 GHz, not the power-limited ~4.6), so P3 gives a reproducible warm start, not the PL1 steady state. "
           "(4) The fixes, applied identically to both codes on both machines: RUN_PREFIX 'setarch x86_64 -R' (mpirun and ranks inherit it; "
           "the per-repeat samples.txt shows the fixed stack address) and PRE_BURN=60 before every timed repeat of both codes; SAMPLE=1 on both; "
           "harness #184. pimpleFoam's case setup (blockMesh, renumberMesh, decomposePar; ~1.4/4.6/16 s stock/x4/x16) runs after the burn, so its "
           "power budget partly refills before its timed solve, which favours pimpleFoam. "
           "P3's 1.67 % was measured on lab-4, ours stock np 4 only; A2's 0.31 % on lab-2, ours x4 np 1 only; Phase B is the first run of the two fixes "
           "combined. ASLR proof: the sampler logs the [stack] address of the lowest-pid rank of the timed code (channel395 or pimpleFoam) every 0.5 s; it was 7ffffffdc000 in every sampled line of every repeat of both codes (check_phaseB.py); a live check of every rank at 10:26 UTC (ours np 8, both labs) found all 8 ranks at 7ffffffdc000 with personality 0x00040000 (ADDR_NO_RANDOMIZE); pimpleFoam's other ranks inherit it from the same mpirun (not sampled one by one). The untimed pre-burn is not prefixed. "
           "Harness: #184 merged as d44f198c (patch v9a2-harness-B.patch on c87748cd, md5 c4fd5ca3; bench files byte-identical to main@d44f198c). "
           "(5) My prediction, in the Phase B prereg before any run: headline lab-4 in [10.8, 11.8] (P 0.75), lab-2 in [10.7, 11.7] (P 0.75), "
           "CLAIMABLE P 0.6. "
           "(6) d1 is under a board-sensor thermal STOP (106-107 C under a load-22 OpenFOAM build) that only a human can clear; lab-2 replaces "
           "d1, as in attempt 1 (orch 04:47 UTC). Aniruddh cleared d1 for use again at ~10:30 UTC, after Phase B had been queued and nearly run; "
           "d1 is not part of this card, whose machines were pre-registered. "
           "(7) Gate jobs 483/484 failed in spin-up on #170's multi-line restart.txt (harness parse; no statistics) and were re-queued as 488-490. "
           "(8) Attempt 1 re-timed lab-4's stock series once (job 492, 4668 steps) and amended lab-2's stock to 4668 steps before any lab-2 "
           "result; attempt 2 uses 4668 on both. "
           "(9) np 8 curve points (ours stock, x4; same fixes) are recorded, not on the card. "
           f"Phase B: MESH 60x50x48, VARIANT {VARIANT}, OURS_STEPS stock=4668 x4=540 x16=173 (as run: {steps_note}), COOL_C 50 before each series, "
           f"5 repeats, P-cores 0-3, timing build {perf_git}, lever keys recorded {sorted(perf_keys)}. Grid per point: " + "; ".join(grids) + ". "
           "pimpleFoam FAIR TIMING (OF_TIMING_HYGIENE=1), its own series in the same job per machine; control x16 np 4 3+3 against that series: "
           + "; ".join(f"{m}: {v}" for m, v in ctl.items()) + ". comm/latency left out on purpose, as in v3-v8."),
  "accuracy": {"file": "acc/errors.json", "ours": "ours", "openfoam": "OF"},
  "holdout": {"chan590": {"file": "h590/errors.json", "ours": "sim"}},
  "configs": {"main": str(B / "run.json"), "holdout_chan590": str(H / "run.json")},
  "refinement": {"file": "ref/errors.json", "refined": "sim", "config": str(F / "run.json")},
  "dt": {"ours": dt, "openfoam": 0.2},
  "perf": {"ours": {}, "openfoam": {}},
}
missing = []
for s in ("stock", "x4", "x16"):
    fos = [ours_dir(m, s) / f"ours-{s}" / "record" / "record.json" for m in PERFS]
    fof = [OFSER[m] / f"of-{s}" / "record" / "record.json" for m in PERFS]
    for code, fl in (("ours", fos), ("openfoam", fof)):
        have = [str(f) for f in fl if f.exists()]
        missing += [str(f) for f in fl if not f.exists()]
        if have: man["perf"][code][s] = have
man["_doc"] = ("A-063 (batch C, external re-audit) RE-GATE, GATES ONLY: the v9 keys and the v9 confirmation procedure (jobs 488-490 recipe, "
    "run.noise 0.32, same grids, spin-ups, windows) on the batch C build (C1a pimpleFoam's per-cell Courant number, C1b diffusion limit, "
    f"C3 face v_rms interpolation; option 1, time.cfl 1.0, Aniruddh ~13:45 UTC 14 Dec), D1-395b lab-4 job 534 and D1-395r lab-4 job 535 on #196 head 4bdffc2a, D1-590 lab-5 job 537 on 6d0fe968 (= 4bdffc2a + #201, case.re_tau_target accepted; numerics identical), builds {gits}; lever keys recorded {keys}. STATISTIC: face. dt.ours = results.dt "
    f"(window mean) of the batch C base run ({dt:.9g}). THE PERF INPUTS ARE v9a2's PHASE B TIMING (c87748cd), NOT a re-time: the speedup "
    "this card prints is NOT a claim and is not v9.1 (whether v9.1 is re-timed is orch's and Aniruddh's call: the window-mean dt moved by "
    f"{100*(dt/0.228349663-1):+.2f} % against v9a2's 0.228349663, against the -7 % pre-registered). "
    "Read only the accuracy, hold-out and refinement verdicts. score.py and spec are main's.")
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "manifest.json").write_text(json.dumps(man, indent=1) + "\n")
print("perf missing:", missing or "none")
p = subprocess.run([sys.executable, "bench/score.py", "--manifest", str(OUT / "manifest.json"), "--spec", str(SPEC)], capture_output=True, text=True)
(OUT / "card.txt").write_text(p.stdout + p.stderr)
print("\n".join(l for l in p.stdout.splitlines() if "|" in l or "headline" in l or "CLAIMABLE" in l))

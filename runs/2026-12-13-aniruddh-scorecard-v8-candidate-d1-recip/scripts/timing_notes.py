#!/usr/bin/env python3
"""notes.md for the v8 D1+recip timing records (first series 424/425 and the ONE stock re-time 431/432), generated from the fetched records."""
import json, re, sys
from pathlib import Path
R = Path("/home/bespoke/bespoke-solvers/results/v8d1")
M = {"d1": ("aniruddh-lab-12900k", "424", "431"), "m4": ("aniruddh-lab-12900k-4", "425", "432")}
KEYS = ("`poisson.solver=mg`, `mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`, `mg_precision=mixed`, **`momentum.reciprocal=true`**, `time.cfl=1.0` (default), "
        "`run.grid_alpha_s=5e-7`, `run.grid_beta_s_per_byte=4.7e-10`")
def table(P, sizes):
    rows = ["| size | np | median ms/step | spread % | repeats | run wall s | process grid |", "|---|---|---|---|---|---|---|"]
    for s in sizes:
        r = json.loads((P / f"ours-{s}" / "record" / "record.json").read_text())
        for pt in r["points"]:
            ts = sorted(x["time_per_step_s"] for x in pt["runs"]); med = ts[len(ts) // 2]
            g = json.loads((P / f"ours-{s}" / "runs" / f"np{pt['np']}-t1-r0" / "run.json").read_text())["results"]["process_grid"]
            w = [x.get("wall_s", 0) for x in pt["runs"]]
            rows.append(f"| {s} | {pt['np']} | {1e3*med:.3f} | {pt['spread_pct']:.2f} | {len(pt['runs'])} | {min(w):.1f}–{max(w):.1f} | {g} |")
    return "\n".join(rows)
def thermal(P):
    st = (P / "state.txt").read_text().splitlines() if (P / "state.txt").exists() else []
    out = []
    for l in st:
        m = re.match(r"state (\S+) (\S+) .*pkg_C (\d+) pkg_throttle_count (\d+)", l)
        if m: out.append(f"{m.group(1)} {m.group(2)}: package {m.group(3)} °C, throttle count {m.group(4)}")
    return "\n".join("- " + x for x in out)
for w, (mach, j1, j2) in M.items():
    for kind in ("timing", "retime"):
        if kind == "timing":
            D = R / f"perf-{w}"; P = D / f"perf-{mach}-m60x50x48-mgf2m7rcp"; sizes = ("stock", "x4", "x16"); job = j1
            steps = "stock=1167 x4=357 x16=173 (pre-registered: v7's cell-steps per run)"
        else:
            D = R / f"retime-{w}"; P = D / f"perf-{mach}-m60x50x48-mgf2m7rcpr"; sizes = ("stock",); job = j2
            steps = "stock=2334 (the ONE re-time: 2 × 1167; rule sent to orch 17:52 UTC, OK'd 17:58 UTC, before it ran)"
        if not P.exists(): print("missing", P); continue
        ver = (D / "job" / "ofctl-verdict.txt").read_text().strip() if (D / "job" / "ofctl-verdict.txt").exists() else "?"
        s0 = (D / "job" / "step0-mpi.txt").read_text().strip() if (D / "job" / "step0-mpi.txt").exists() else ""
        title = ("v8 D1+recip candidate timing" if kind == "timing" else "v8 D1+recip candidate: the ONE stock re-time")
        txt = f"""# {title} on `{mach}` (job {job}): ours on 60x50x48 boxes with `momentum.reciprocal` on

**Question.** Our solver's time per step for the v8 candidate scorecard (O-020 D1 + A-049; Aniruddh's REPLACE via orch 17:19 UTC 13 Dec),
as pre-registered in `prereg-v8d1.md` (sent to orch 17:26 UTC, OK'd 17:37 UTC). This is a timing record, not a speedup claim: a speedup is quoted
only from the scorecard `scorecard-v8-candidate-D1-recip`.

**Setup.**
- Build: d8b53e4 (`aniruddh/v8-d1-preview` = main 505b3bc + A-049 3ce2381), `build-perf-v8d1`, `-Werror`, ctest 12/12. Main after #151's squash
  merge (2f7d2f5; main 7a16b0f at the card) has `solvers/ bench/ cases/` equal to d8b53e4's.
- Harness: main's `bench/perf_channel395.sh`, `MESH=60x50x48 DIMS=auto OURS_ONLY=1 VARIANT={P.name.split('-')[-1]}`, `OURS_STEPS` {steps}, COOL_C 50,
  5 repeats, P-cores 0–3, laminar start. RECORD from the laptop (the labs have no coord checkout); hostnames redacted.
- Keys: {KEYS}.
{"- Step 0 (before timing): " + s0 if s0 else ""}

**Results** (time per step from the solver's `step` timer, warm-up excluded):

{table(P, sizes)}

**pimpleFoam control** (x16 np 4, 3 runs before and 3 after ours' series, against v6's series value): {ver}

**Machine state** (harness `state.txt`):
{thermal(P)}
"""
        if kind == "timing" and w == "d1":
            txt += "\n**Note.** Stock np 2 (7.0 %) and np 4 (6.5 %) exceed the spec's 5 % spread rule: short runs (5.6–9.4 s) and package throttling during the stock series. Re-timed once under a rule fixed before it ran: `v8d1-retime-lab-12900k`.\n"
        if kind == "timing" and w == "m4":
            txt += "\n**Note.** Stock np 4 (7.3 %, bimodal: repeats 1–3 at 4.28–4.37 ms, 4–5 at 4.59–4.60 ms; no throttling) exceeds the spec's 5 % spread rule; runs 5.0 s. Re-timed once under a rule fixed before it ran: `v8d1-retime-lab-12900k-4`.\n"
        if kind == "retime":
            txt += ("\n**Rule (fixed before it ran):** every re-timed stock point on both machines ≤ 5 % with 5 repeats → the re-timed stock series replace both machines' "
                    "whole stock series in the card; otherwise the card is NOT CLAIMABLE as measured, with no further re-time. **Outcome: passed on both machines.** "
                    "Jobs 429/430 (queued 17:59 UTC) stopped at the tree check before any run (a short-sha length bug in the check); this ran as 431/432 at 18:00 UTC.\n")
        (D / "notes.md").write_text(txt)
        print("wrote", D / "notes.md", len(txt))

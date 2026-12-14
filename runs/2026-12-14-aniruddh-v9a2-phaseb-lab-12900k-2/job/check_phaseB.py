#!/usr/bin/env python3
"""Independent checks of Phase B (v9 attempt 2) before the card is believed, pass or fail (results/v9a2/phaseB/{m2,m4}).
Per machine, per code/size/np:
- 5 repeats, steps as pre-registered (ours 4668/540/173, OF 420/45/25);
- spread recomputed from the runs (wall, as the record);
- every repeat's pre-burn ran its full 60 s (clocks.txt);
- the sampler saw ranks, and every sampled rank had the fixed stack address (ASLR off).
Also: each job's controls recomputed against its own of-x16 np 4 series, and the tree / patch facts.
Usage: python3 results/v9a2/check_phaseB.py > results/v9a2/phaseB-checks.txt"""
import json, re, statistics
from pathlib import Path

B = Path("results/v9a2/phaseB")
STEPS = {"ours": {"stock": 4668, "x4": 540, "x16": 173}, "of": {"stock": 420, "x4": 45, "x16": 25}}
bad = []
for m in ("m4", "m2"):
    root = B / m
    perf = next(root.glob("perf-*-v9a2"), None)
    print(f"== {m}: {perf.name if perf else 'NO PERF DIR'}")
    if not perf:
        bad.append(f"{m}: no perf dir"); continue
    print("   commit:", " | ".join((root / "commit.txt").read_text().split("\n")[:7]))
    print("   machine:", " | ".join(l for l in (root / "machine.txt").read_text().splitlines() if l.startswith(("FIX", "PRE_BURN", "RUN_PREFIX", "SAMPLE", "ASLR"))))
    for code in ("ours", "of"):
        for s in ("stock", "x4", "x16"):
            rec = perf / f"{code}-{s}" / "record" / "record.json"
            if not rec.exists():
                bad.append(f"{m} {code}-{s}: no record"); print(f"   {code}-{s}: NO RECORD"); continue
            for p in json.loads(rec.read_text())["points"]:
                n = p["np"]; runs = p["runs"]
                w = [r["wall_s"] for r in runs]; t = [r["time_per_step_s"] for r in runs]
                sp = 100 * (max(w) - min(w)) / statistics.median(w)
                st = {r.get("steps") for r in runs}
                burns, stacks, nsamp = [], set(), 0
                for i in range(len(runs)):
                    rd = perf / f"{code}-{s}" / "runs" / f"np{n}-t1-r{i}"
                    c = (rd / "clocks.txt").read_text() if (rd / "clocks.txt").exists() else ""
                    burns.append(bool(re.search(r"pre-burn: triad on \d+ ranks for (6[0-9]) s \(timeout rc 124", c)))
                    smp = (rd / "samples.txt").read_text() if (rd / "samples.txt").exists() else ""
                    for line in smp.splitlines():
                        mm = re.search(r"procs (\d+) .* stack (\S+)", line)
                        if mm and int(mm.group(1)) > 0:
                            nsamp += 1; stacks.add(mm.group(2))
                ok = (len(runs) == 5 and st == {STEPS[code][s]} and abs(sp - p["spread_pct"]) < 0.05 and sp <= 5.0
                      and all(burns) and stacks == {"7ffffffdc000"} and nsamp > 0)
                if not ok: bad.append(f"{m} {code}-{s} np{n}")
                print(f"   {code:4} {s:5} np{n}: median {statistics.median(t)*1e3:9.4f} ms/step, wall spread {sp:5.2f} % (record {p['spread_pct']:.2f}), "
                      f"repeats {len(runs)}, steps {sorted(st)}, burns full {sum(burns)}/{len(burns)}, sampled-rank lines {nsamp}, "
                      f"stacks {sorted(stacks)} {'OK' if ok else 'CHECK'}")
    pts = json.loads((perf / "of-x16" / "record" / "record.json").read_text())["points"]
    ser = [q for q in pts if q["np"] == 4][0]["median_time_per_step_s"]
    ctl = [r["time_per_step_s"] for k in ("pre", "post") for r in json.loads((root / f"ofctl-{k}" / "record" / "record.json").read_text())["points"][0]["runs"]]
    d = statistics.median(ctl) / ser - 1
    print(f"   control: runs {[round(x, 4) for x in ctl]} median {statistics.median(ctl):.5f} vs series {ser:.5f}: {100*d:+.2f} % "
          f"{'STANDS' if abs(d) <= 0.03 else 'FAILS'}; job's own verdict: {(root / 'ofctl-verdict.txt').read_text().strip()}")
    if abs(d) > 0.03: bad.append(f"{m} control")
print("\nCHECKS:", "all OK" if not bad else f"CHECK {bad}")

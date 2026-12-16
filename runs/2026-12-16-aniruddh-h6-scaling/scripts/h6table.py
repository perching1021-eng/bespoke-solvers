#!/usr/bin/env python3
"""A-068 host6: per-point table from the final records (time per step, dt, cost per unit simulated time, ratio OF / ours,
parallel efficiency from np 1), with each point's final verdict and the registered predictions next to it.
Usage: h6table.py FINAL_DIR CHECK_JSON... (the last check of each size and code wins; job 017's cont/ checks cover all)"""
import json
import sys
from pathlib import Path

DT = {"ours": 0.229784532, "of": 0.2}   # the manifest's dt (score.py's): ours from a063-regate-v9keys, OF fixed
# predict-s1.txt (addendum 2 final, package 1 re-derived): model A centre [range], model B centre, per size and np
PRED = {
    "stock": {1: (6.52, 6.4, 6.6, 6.50), 2: (6.69, 6.2, 7.1, 6.65), 4: (6.93, 5.9, 8.0, 7.03), 8: (7.38, 5.9, 9.3, 7.46),
              16: (7.38, 5.9, 9.3, 7.46), 18: (7.48, 5.9, 9.5, 7.54)},
    "x4": {1: (7.95, 7.8, 8.1, 7.95), 2: (8.36, 7.7, 8.9, 8.38), 4: (8.92, 7.7, 10.3, 8.83), 8: (9.88, 8.0, 12.4, 9.97),
           16: (9.87, 8.0, 12.4, 9.96), 18: (10.07, 8.1, 12.7, 10.13)},
    "x16": {1: (9.04, 8.8, 9.3, 9.11), 2: (9.74, 9.0, 10.4, 9.92), 4: (10.63, 9.3, 12.2, 10.11), 8: (12.00, 9.9, 14.9, 9.57),
            16: (11.99, 9.9, 14.9, 9.56), 18: (12.26, 10.1, 15.3, 9.70)},
}
final, checks = Path(sys.argv[1]), sys.argv[2:]
verdict = {}
for c in checks:
    for v in json.load(open(c)):
        verdict[("ours" if v["code"] == "ours" else "of", v["size"], v["np"])] = "FAILED" if v["verdict"] == "RETIME" else v["verdict"]
T = {}
for code in ("ours", "of"):
    for size in ("stock", "x4", "x16"):
        rec = json.load(open(final / f"{code}-{size}" / "record" / "record.json"))
        for p in rec["points"]:
            T[code, size, p["np"]] = p["median_time_per_step_s"]
card = final.name == "card"
print("Registered card (pre-registration, headline x16 np 18): NOT CLAIMABLE, the headline is FAILED for both codes (addendum 1).")
print("Card per Aniruddh's decision (orch 01:42 UTC 16 Dec): np 1-16, headline x16 np 16, a deviation chosen after the np 18 failure;"
      " its verdict is score.py's (results/eval/h6-v9keys-ofhyg/card.txt).")
print(("This table: the card (np 1-16; np 18 is in the full records, FAILED or excluded)." if card else
       "This table: the full records (np 1-18; np 18 is excluded from the card).") + " FAILED points are shown in brackets.")
print("cost = time per step / dt (s per unit simulated time); ratio = cost OF / cost ours; eff = t(1) / (np t(np)) per code")
print(f"dt ours {DT['ours']} (manifest), dt OF {DT['of']}")
for size in ("stock", "x4", "x16"):
    print(f"\n{size}")
    print(f"{'np':>3} {'ours ms':>9} {'OF ms':>9} {'ours cost':>10} {'OF cost':>10} {'ratio':>6} {'eff ours':>8} {'eff OF':>7}  "
          f"{'pred A [range]':>18} {'pred B':>6}  verdict")
    for n in sorted({k[2] for k in T if k[1] == size}):
        to, tf = T["ours", size, n], T["of", size, n]
        co, cf = to / DT["ours"], tf / DT["of"]
        eo, ef = T["ours", size, 1] / (n * to), T["of", size, 1] / (n * tf)
        vo, vf = verdict.get(("ours", size, n), "?"), verdict.get(("of", size, n), "?")
        ok = vo == "CLEAN" and vf == "CLEAN"
        a, lo, hi, b = PRED[size][n]
        ratio = f"{cf / co:6.2f}" if ok else f"[{cf / co:4.2f}]"
        hit = ("in" if lo <= cf / co <= hi else "OUT") if ok else "-"
        print(f"{n:>3} {to * 1e3:9.3f} {tf * 1e3:9.2f} {co:10.4f} {cf:10.3f} {ratio:>6} {(f'{eo:.2f}' if vo == 'CLEAN' else f'[{eo:.2f}]'):>8} {(f'{ef:.2f}' if vf == 'CLEAN' else f'[{ef:.2f}]'):>7}  "
              f"{a:6.2f} [{lo:4.1f}-{hi:4.1f}] {hit:>3} {b:6.2f}  ours {vo}, OF {vf}")

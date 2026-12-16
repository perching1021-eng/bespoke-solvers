#!/usr/bin/env python3
"""v11b (A-072): the projection's primary row against the pre-registered predictions (prereg-v11b.md §3), as a markdown table.
Run from the repo root after v11bproj.py: python3 results/v11b/prereg_check.py [results/v11b/out/proj.json] [results/v11bcal-m4]"""
import json, sys
from pathlib import Path

PJ = Path(sys.argv[1] if len(sys.argv) > 1 else "results/v11b/out/proj.json")
CAL = Path(sys.argv[2] if len(sys.argv) > 2 else "results/v11bcal-m4")
d = json.load(open(PJ))
P = d["P"]
PRI = "**v11b node share, vs fair-timing pimpleFoam (primary)**"
s, w = d["rows"][PRI + "|strong"], d["rows"][PRI + "|weak"]
i = {p: P.index(p) for p in (1000, 100000, 1000000)}
B = d["decisionB"]
bs, bw = B[PRI + "|strong"], B[PRI + "|weak"]
inr = lambda x, lo, hi: "in range" if lo <= x <= hi else ("above range" if x > hi else "below range")
L = ["| prediction (v11.1 fair → v11b centre [range]) | v11b | verdict |", "|---|---|---|"]
L.append(f"| strong 1e3: 12.44 → 9.6 [8.6, 10.6] | {s[i[1000]]:.2f} | {inr(s[i[1000]], 8.6, 10.6)} |")
wmin, wmax = min(w), max(w)
L.append(f"| weak, all p: 11.07–11.17 → 8.5 [7.6, 9.4], flat (max/min ≤ 1.03) | {wmin:.2f}–{wmax:.2f}, max/min {wmax / wmin:.3f} | "
         f"{inr(wmin, 7.6, 9.4) if inr(wmin, 7.6, 9.4) == inr(wmax, 7.6, 9.4) else 'partly in range'}"
         f"{', flat' if wmax / wmin <= 1.03 else ', NOT flat'} |")
L.append(f"| strong 1e5: 5.34 → 3.6 [3.0, 4.6] | {s[i[100000]]:.2f} | {inr(s[i[100000]], 3.0, 4.6)} |")
L.append(f"| strong 1e6: 6.18 → 5.0 [4.2, 5.6] | {s[i[1000000]]:.2f} | {inr(s[i[1000000]], 4.2, 5.6)} |")
ok = lambda b: "PASS" if b["c1"] and b["c2"] else "FAIL"
L.append(f"| Decision B strong: PASS, R(1e6)/R(1e5) ≈ 1.4 (P 0.85) | {ok(bs)}, {bs['q']:.2f} | "
         f"{'PASS as predicted' if ok(bs) == 'PASS' else 'MISSED'}; ratio {'near' if abs(bs['q'] - 1.4) <= 0.15 else 'off'} 1.4 |")
L.append(f"| Decision B weak: PASS, ≈ 1.0 (P 0.9) | {ok(bw)}, {bw['q']:.2f} | {'PASS as predicted' if ok(bw) == 'PASS' else 'MISSED'} |")
L.append(f"| structure constants kept within 5 % (P 0.7) | refitted (bytes 1.063 at np 4, 0.911 at np 64) | MISSED |")
sm = CAL / "spread-main.txt"
if sm.exists():
    rows = [ln.split() for ln in sm.read_text().split("\n") if ln.strip()]
    over = [f"{r[0]} {r[1]} %" for r in rows if float(r[1]) > 5.0]
    L.append(f"| every block ≤ 5 % before re-times (P 0.6) | {'all ≤ 5 %' if not over else 'over: ' + ', '.join(over)} | "
             f"{'as predicted' if not over else 'MISSED'} |")
print("\n".join(L))

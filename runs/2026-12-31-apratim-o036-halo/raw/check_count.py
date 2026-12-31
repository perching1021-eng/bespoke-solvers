#!/usr/bin/env python3
"""Counted (bench/mpicount, GRI 100x40, difference of two run lengths, busiest rank) against halo.py, per step."""
import json, re
from halo import halo
print("| grid | code | stages, iterations | messages counted | model | waits counted | model | bytes counted | model |\n" + "|---" * 9 + "|")
for g in ("4x1", "2x2", "4x2", "2x4"):
    px, py = map(int, g.split("x"))
    for w in ("old", "new"):
        f = [json.load(open(f"count/{g}/{w}-{t}/mpicount.json"))["functions"] for t in ("0.002", "0.006")]
        L = [re.findall(r"stages (\d+) its (\d+)", open(f"count/{g}/{w}-{t}/log").read()) for t in ("0.002", "0.006")]
        n = len(L[1]) - len(L[0])
        s, it = ((sum(int(x[k]) for x in L[1]) - sum(int(x[k]) for x in L[0])) / n for k in (0, 1))
        d = lambda name, what: (f[1].get(name, {what: {"max": 0}})[what]["max"] - f[0].get(name, {what: {"max": 0}})[what]["max"]) / n
        send = "Sendrecv" if w == "old" else "Isend"
        t, msgs, waits, data = halo(100, 40, px * py, "now" if w == "old" else "four", w == "new", grid=(px, py), s=s, it=it)
        extra = d("Isend", "calls") if w == "old" else 0
        cw = d("Sendrecv", "calls") + d("Null_p2p", "calls") * 0 if w == "old" else d("Waitall", "calls")
        print(f"| {g} | {w} | {s:.1f}, {it:.1f} | {d(send, 'calls'):.1f} | {msgs:.1f} | {cw:.1f} | {waits:.1f} | {d(send, 'bytes'):.0f} | {data:.0f} |")

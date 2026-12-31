#!/usr/bin/env python3
"""Refinement rule for another version, from distances to the frozen solver on the same mesh and the frozen solver's official errors on both meshes:
|E(run) - distance| <= E(frozen); and the error grows by no more than n, the distance of the run's own two meshes. python3 tight.py first|v2"""
import json, sys
from diff import compare
R="../../.collab/coord/runs/2026-12-29-aniruddh-scored-accuracy-08a2fbcc/raw/"
def err(f,t,q):
    r=json.load(open(R+f))["times"][t]["runs"]["ours"]; return r[q] if q in r else r["errors"][q]
U=json.load(open(R+"one-main.json"))["times"]; c=sys.argv[1]; ts=("0.2","0.3","0.5")
a=compare(f"runs/{c}-400/out","runs/frozen-400/out",times=ts); b=compare(f"runs/{c}-800/out","runs/frozen-800/out",times=ts)
n=compare(f"runs/{c}-800/out",f"runs/{c}-400/out",times=ts)
print("| t [s] | quantity | change on 400x160 | on 800x320 | n | growth of the error, least | most | allowed u | rule |\n"+"|---"*9+"|")
for t in b:
    for q in b[t]:
        ea,eb,u=err("one-main.json",t,q),err("one-finer.json",t,q),U[t]["u"][q]; x,y=a[t][q],b[t][q]
        lo,hi=abs(y-eb)-(x+ea),min(y+eb-abs(x-ea),n[t][q])
        print(f"| {t} | {q} | {x:.1e} | {y:.1e} | {n[t][q]:.1e} | {lo:.1e} | {hi:.1e} | {u:.1e} | {'holds' if hi<=u else 'MISSES' if lo>u else 'open'} |")

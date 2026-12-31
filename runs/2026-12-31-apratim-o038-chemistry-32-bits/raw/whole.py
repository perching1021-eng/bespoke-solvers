#!/usr/bin/env python3
"""Whole GRI runs with the matrix in 32 bits against the frozen solver: largest change over 0.2, 0.3, 0.5 s, and work, mass, elements. Run beside diff.py (record o037)."""
import re, sys
from pathlib import Path
sys.path.insert(0,"."); from diff import compare
P=Path("../o038/run"); F=Path("runs")
pairs=[("100x40, 8 ranks",P/"f32-100-r8",F/"frozen-gri-100x40"),("200x80, 8 ranks",P/"f32-200-r8",F/"frozen-gri-200x80"),("200x80, 1 rank",P/"f32-200-r1",F/"frozen-gri-200x80-r1"),
 ("64 bits, 100x40, 8",P/"f64-100-r8",F/"frozen-gri-100x40"),("64 bits, 200x80, 8",P/"f64-200-r8",F/"frozen-gri-200x80"),
 ("for scale: frozen, 200x80, 1 against 8 ranks",F/"frozen-gri-200x80-r1",F/"frozen-gri-200x80")]
def log(d):
    s=(d/"log").read_text(); e=max(abs(float(x)) for l in re.findall(r"^ELEMENTS t \S+(.*)$",s,re.M) for x in re.findall(r"[A-Z][a-z]? (-?[\d.]+e[+-]\d+)",l))
    w=re.search(r"cells integrated ([\d.]+) %; steps per integrated cell ([\d.]+), rejected ([\d.]+), idle lanes ([\d.]+) %",s); m=re.search(r"END steps (\d+).*largest mass error (\S+)",s)
    last=re.findall(r"^ELEMENTS t \S+(.*)$",s,re.M)[-1]
    return f"steps {m[1]}, mass {m[2]}, elements {e:.2e}, integrated {w[1]} %, steps per cell {w[2]}, rejected {w[3]}, idle {w[4]} %; at the end:{last}"
for n,a,b in pairs:
    if not (a/"done").exists(): print(n,"not finished"); continue
    d=compare(a/"out",b/"out",times=("0.2","0.3","0.5"),gri=True)
    print(n,"| "+" | ".join(f"{q} {max(d[t][q] for t in d):.1e}" for q in d["0.2"])); print("   ",log(a)); print("    was",log(b))

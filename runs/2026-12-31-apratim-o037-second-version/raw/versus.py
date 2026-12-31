#!/usr/bin/env python3
"""v2 without the first step of #271 against the frozen solver: largest change over 0.2, 0.3 and 0.5 s in every gated quantity, and mass, elements, iterations, steps."""
import re
from pathlib import Path
from diff import compare
def log(n):
    s=open(f"runs/{n}/log").read()
    el=max(abs(float(x)) for l in re.findall(r"^ELEMENTS t \S+(.*)$",s,re.M) for x in re.findall(r"[A-Z][a-z]? (-?[\d.]+e[+-]\d+)",l))
    m=re.search(r"END steps (\d+).*stages ([\d.]+) iterations ([\d.]+); largest mass error (\S+)",s)
    return m[1],m[3],m[4],f"{el:.2e}"
for ch in ("one","gri"):
    print()
    for i,(m,r) in enumerate((m,r) for m in ("100x40","200x80") for r in ("","-r1")):
        a,b=f"v2b-{ch}-{m}{r}",f"frozen-{ch}-{m}{r}"
        if not all(Path(f"runs/{x}/done").exists() for x in (a,b)): print("not finished:",a); continue
        d=compare(f"runs/{a}/out",f"runs/{b}/out",times=("0.2","0.3","0.5"),gri=ch=="gri"); q=list(d["0.2"])
        if not i: print(f"{ch}\n| mesh, ranks | "+" | ".join(q)+" | steps | iterations | largest mass error | largest element error |\n"+"|---"*(len(q)+5)+"|")
        f,v=log(b),log(a)
        print(f"| {m}, {1 if r else 8} | "+" | ".join(f"{max(d[t][k] for t in d):.1e}" for k in q)+" | "+" | ".join(x if x==y else f"{x} -> {y}" for x,y in zip(f,v))+" |")

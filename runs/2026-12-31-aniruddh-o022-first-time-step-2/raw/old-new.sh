# old-new.sh : apratim's fields of our solver on 400x160 (old and new first step, averaged onto 100x40) against OpenFOAM on 400x160 with deltaT 1e-6, 1e-7, 1e-8. rms/range of the OpenFOAM field. Test runs, for #271 only.
cd ~/bespoke-solvers/results/firststep; nice -n 19 taskset -c 39 python3 -I - <<'P'
import sys; sys.path.insert(0,'../scored/acc4/kit/cases/counterflow2d')
from accuracy import state, flame_position
from pathlib import Path as P
from math import sqrt
F=["T","CH4","O2","CO2","H2O","Ux","Uy"]; M=P("../o022/runs/from-m4")
of={"1e-6":[M/"T3-mp-co005",M/"T3-cont-co005"],"1e-7":[P("m400-1e-7"),P("m400c-1e-7")],"1e-8":[P("m400-1e-8")]}
def ours(w,t):
    L=open(f"o034-fields/f/ours-400x160-on-100x40-{w}-first-step-{t}.txt").read().split("\n"); n=L[0].lstrip("# ").split()
    r=[list(map(float,l.split())) for l in L[1:] if l.strip()]; assert n==F and len(r)==4000,(n,len(r)); return {q:[x[i] for x in r] for i,q in enumerate(n)}
def rms(a,b): return sqrt(sum((x-y)**2 for x,y in zip(a,b))/len(b))/(max(b)-min(b))
print("| t [s] | OpenFOAM deltaT | ours, first step | "+" | ".join(F)+" | peak T | flame [mm] |\n"+"|---"*12+"|")
for t in ("0.1","0.2"):
    for d,r in of.items():
        if not any((x/t/"T").is_file() for x in r): continue
        s=state(r,t,F)
        for w in ("old","new"):
            g=ours(w,t); print(f"| {t} | {d} | {w} | "+" | ".join(f"{rms(g[q],s['fields'][q]):.1e}" for q in F)+f" | {abs(max(g['T'])/s['peak_T']-1):.1e} | {abs(flame_position(g['T'])-s['flame_mm']):.1e} |")
s=state(of["1e-7"],"0.2",F)["fields"]["Uy"]; u=ours("old","0.2")["Uy"]; R=[u[k:k+100] for k in range(0,4000,100)]
print("check of the order of the rows, Uy at 0.2 s: as read %.1e, south-north turned %.1e, west-east turned %.1e"%(rms(u,s),rms(sum(R[::-1],[]),s),rms(sum([x[::-1] for x in R],[]),s)))
P

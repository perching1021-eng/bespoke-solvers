# whatif8.sh : NOT a rule. What every entry would look like if the change of OpenFOAM's first step from 1e-7 to 1e-8 were in u as well, on top of what is in it now (1e-6 to 1e-7, where the rule adds it). At 0.3 and 0.5 s the change at 0.2 s counts, OH and CO take the largest species change, as in the rule.
cd ~/bespoke-solvers/results/scored; nice -n 19 taskset -c 39 python3 -I - <<'P'
import sys,json; sys.path.insert(0,"acc4/kit/cases/counterflow2d")
from accuracy import state,errors
from pathlib import Path as P
s=json.load(open("acc4/kit/bench/eval/counterflow2d.json"))["accuracy"]; cap=lambda q:s["caps"].get(q,s["caps"]["fields"]); B=["T","CH4","O2","CO2","H2O","Ux","Uy"]; F=P("../firststep")
def change(a,b):
    r={}
    for t in ("0.1","0.2"):
        x,y=(state([F/n for n in k],t,B) if any((F/n/t/"Qdot").is_file() for n in k) else None for k in (a,b))
        if x and y: r[t]=errors(x,y)[0]; m=max(r[t][q] for q in ("CH4","O2","CO2","H2O")); r[t].update(OH=m,CO=m)
    return r
C={"0.1 m/s":change(("m400-1e-7","m400c-1e-7"),("m400-1e-8","m400c-1e-8")),"0.2 m/s":change(("h400-1e-7","h400c-1e-7"),("h400-1e-8","h400c-1e-8"))}
for k,c in C.items():
    for t,e in c.items(): print(k,t,"s, 1e-7 to 1e-8:"," ".join(f"{q} {v:.1e}" for q,v in e.items()))
for f,v,k in (("hold-one","one-reaction","0.2 m/s"),("one3-main","one-reaction","0.1 m/s"),("gri3-main","gri","0.1 m/s")):
    T=json.load(open(f+".json"))["times"]; skip={(str(x["time_s"]),x["quantity"]) for x in s["not_scored"] if x["variant"]==v}
    for t in ("0.1","0.2","0.3","0.5"):
        o=T.get(t,{}); c=C[k].get(t if t=="0.1" else "0.2")
        if not o.get("u") or not c: print(f"\n{f} {t} s: not there"); continue
        n=0; L=[]; w=(0,)
        for q in s["fields"][v]+["heat","peak_T","flame_mm"]:
            if (t,q) in skip: continue
            of,e,u=o["runs"]["openfoam"][q],o["runs"]["ours"][q],o["u"][q]; lim=min(cap(q)*s["max_uncertainty_over_cap"][t],of/2); bar=min(of,cap(q)); z=u+c[q]
            a="INCOMPLETE" if u>lim else "MISSED" if e+u>bar else "ok"; b="INCOMPLETE" if z>lim else "MISSED" if e+z>bar else "ok"; n+=b=="ok"; w=max(w,(z/lim,q))
            if a!=b or b!="ok": L.append(f"   {q}: u {u:.1e} -> {z:.1e}, limit {lim:.1e}; ours + u {e+u:.1e} -> {e+z:.1e}, bar {bar:.1e}: {a} -> {b}")
        print(f"\n{f} {t} s: {n} ok with it, largest u {100*w[0]:.0f} % of its limit ({w[1]})"); print("\n".join(L) if L else "   no entry changes")
P

"""Mesh convergence of the start with each rule: fields averaged onto 100x40 (exact block averages; Ux, Uy are cell values in the snapshots), change from each mesh to the next, rms over range."""
import os
exec(open('REPO/results/a081/compare.py').read().split("for case in")[0])
M='REPO/results/a081/mesh/'
def coarse(n,c,t):
    k=n//100; nx=n; out={}
    for f in ('T','U','CO2','CH4'):
        for q,v in field(f'{M}{n}/{c}/out/{t}/{f}').items():
            out[q]=[sum(v[(j*k+b)*nx+i*k+a] for b in range(k) for a in range(k))/k/k for j in range(40) for i in range(100)]
    return out
for t in ('0.002','0.005','0.01','0.02','0.05','0.1'):
    print(f"t = {t} s")
    for c in ('D1e-6','F0.125','F0.03125'):
        L=[coarse(n,c,t) for n in (100,200,400,800) if os.path.exists(f'{M}{n}/{c}/out/{t}/T') and 'END' in open(f'{M}{n}/{c}/log').read()]
        print(f"   {c:9s}"+"  ".join(f"{q}: "+" ".join(f"{rel(b[q],a[q]):.1e}" for a,b in zip(L,L[1:])) for q in ('T','Ux','Uy','CO2')))

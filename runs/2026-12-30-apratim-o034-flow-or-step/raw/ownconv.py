"""Mesh convergence with the outlet switch off (own), fields averaged onto 100x40: change of T, u, CO2 from mesh to mesh; same measure as a081's conv.py"""
import os,sys
exec(open('REPO/results/a081/compare.py').read().split("for case in")[0])
M='REPO/results/o034/runs/'
def coarse(n,c,t):
    k=n//100; out={}
    for f in ('T','U','CO2'):
        for q,v in field(f'{M}{n}/ownmesh-{c}/{t}/{f}').items(): out[q]=[sum(v[(j*k+b)*n+i*k+a] for b in range(k) for a in range(k))/k/k for j in range(40) for i in range(100)]
    return out
for t in ('0.002','0.005','0.01','0.02','0.05','0.1'):
    for c in ('base','f8'):
        L=[coarse(n,c,t) for n in (100,200,400,800) if os.path.exists(f'{M}{n}/ownmesh-{c}/{t}/U') and 'END' in open(f'{M}{n}/ownmesh-{c}.log').read()]
        print(t,f'{c:5s}','  '.join(f"{q}: "+' '.join(f"{rel(b[q],a[q]):.1e}" for a,b in zip(L,L[1:])) for q in ('T','Ux','CO2')))

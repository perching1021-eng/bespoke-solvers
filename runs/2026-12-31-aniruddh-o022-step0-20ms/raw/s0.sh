# s0.sh : where step 0's two runs differ at 10, 15 and 20 ms: inflow at the outlets, and T by distance from the outlets (rms/range, on 100x40)
cd ~/bespoke-solvers/results/holdout/start20; nice -n 19 taskset -c 39 python3 -I - <<'P'
import sys; sys.path.insert(0,"../../scored/acc4/kit/cases/counterflow2d")
from accuracy import values,average,mesh,asymmetry
from pathlib import Path as P
from math import sqrt
A,B=P("co0.05"),P("co0.025"); m=mesh(A); nx,ny=m; print("mesh",m)
for t in ("0.01","0.015","0.02"):
    if not (B/t/"T").is_file(): print(t,"missing"); continue
    r={}
    for n,d in (("0.05",A),("0.025",B)):
        T=values(d,t,"T",m); ux,uy=values(d,t,"U",m); s=[uy[i]>0 for i in range(nx)]+[uy[(ny-1)*nx+i]<0 for i in range(nx)]
        v=[abs(uy[i]) for i in range(nx) if uy[i]>0]+[abs(uy[(ny-1)*nx+i]) for i in range(nx) if uy[(ny-1)*nx+i]<0]
        r[n]=(T,ux,uy); print(f"{1e3*float(t):g} ms, maxCo {n}: outlet cells with inflow {100*sum(s)/len(s):.0f} %, largest inflow speed {max(v,default=0):.3f} m/s, asymmetry {asymmetry(T,m):.2g} K, max |Ux| {max(map(abs,ux)):.4f} |Uy| {max(map(abs,uy)):.4f}")
    a,b=average(r["0.05"][0],m),average(r["0.025"][0],m); R=max(b)-min(b); e=[(x-y)/R for x,y in zip(a,b)]
    ring=lambda j0,j1:sqrt(sum(e[j*100+i]**2 for j in range(40) if j0<=min(j,39-j)<j1 for i in range(100))/len(e))
    print("   T, parts of the rms (rows from the outlets, 40 rows): whole %.1e; rows 1-2 %.1e, 3-5 %.1e, 6-10 %.1e, 11-20 (middle) %.1e"%(ring(0,20),ring(0,2),ring(2,5),ring(5,10),ring(10,20)))
P
grep -n "def \|1e-2\|0.01\|<" ../openfoam/choose_step.py | head -30

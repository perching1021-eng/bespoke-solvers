# State at 10 ms: mean 293/T, the zero of the centreline ux [mm], largest T difference between the halves [K]
import sys; sys.path.insert(0,'../oacc/cases/counterflow2d')
from pathlib import Path as P
from accuracy import mesh, values
def row(name,r,t='0.01'):
    r=P(r)
    if not (r/t/'T').is_file(): print(name,'missing',t); return
    m=mesh(r); nx,ny=m; T=values(r,t,'T',m); ux,uy=values(r,t,'U',m)
    c=[0.5*(ux[(ny//2-1)*nx+i]+ux[ny//2*nx+i]) for i in range(nx)]
    z=[(i+0.5+c[i]/(c[i]-c[i+1]))*20/nx for i in range(nx-1) if c[i]>0>=c[i+1]]
    a=max(abs(T[j*nx+i]-T[(ny-1-j)*nx+i]) for j in range(ny//2) for i in range(nx))
    print('%-34s %-6s mean 293/T %.4f  zero of ux %s mm  asymmetry %.2g K'%(name,t,sum(293/x for x in T)/len(T),' '.join('%.2f'%x for x in z),a))
for n in "M2-shipped M2-shipped-co01 M2-co02 M2-co01 M2-co005 M4-co02 M4-co01 M4-co005 M4-co0025 M4-co02-Ulin M4-co01-Ulin".split(): row('chemistry off '+n,'start/'+n)
for n in ("M4-from10ms-co02","M4-from10ms-co01"):
    for t in ('0.012','0.016','0.02','0.024','0.03'): row('chemistry off '+n,'start/'+n,t)
for n in sorted(x.name for x in P('runs').iterdir() if x.name.startswith(('G4','G2'))):
    for t in ('0.01','0.02','0.05','0.06'):
        if (P('runs')/n/t/'T').is_file(): row('GRI '+n,'runs/'+n,t)

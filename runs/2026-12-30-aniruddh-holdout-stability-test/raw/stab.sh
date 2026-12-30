# stab.sh : the stability test of ADR-0010 section 8: one400-test-co01 (0.1 from 0.1 s) against one400-cont-co005, at 0.2 and 0.3 s. Limits fixed by orch, 30 Dec 14:54 UTC: T 3e-3, asymmetry 1 K, velocities 5 %.
cd ~/bespoke-solvers/results/holdout/ref; tail -c 2000 one400-test-co01/log.reactingFoam | grep -q '^End' || { echo "still running"; exit 9; }
nice -n 19 python3 -I - <<'X'
import sys; sys.path[:0]=['../../scored/acc2','../openfoam']
from accuracy import state
from choose_step import read, state as cs
from pathlib import Path as P
def U(d):
    s=(d/'U').read_text(); a=s.index('internalField'); a=s.index('(\n',a)+2; b=s.index('\n)',a); x=y=0.
    for l in s[a:b].split('\n'):
        p=l[1:-1].split(); x=max(x,abs(float(p[0]))); y=max(y,abs(float(p[1])))
    return x,y
A,B=P('one400-test-co01'),P('one400-cont-co005'); ok=True
for t in ('0.2','0.3'):
    f=[]
    for d in (A,B):
        T,nx,ny=read(d,t); a,b=nx//100,ny//40
        c=[sum(T[(j*b+q)*nx+i*a+p] for q in range(b) for p in range(a))/(a*b) for j in range(40) for i in range(100)]
        f.append((cs(T,nx,ny),c))
    rms=lambda x,y:(sum((p-q)**2 for p,q in zip(x,y))/len(x))**.5
    whole=rms(f[0][1],f[1][1])/(max(f[1][1])-min(f[1][1])); inner=rms(f[0][0][2],f[1][0][2])/f[1][0][3]
    u,v=U(A/t),U(B/t); dv=[abs(p-q)/q for p,q in zip(u,v)]
    good=whole<3e-3 and f[0][0][0]<1 and max(dv)<.05; ok&=good
    s,r=(state([d],t,["T"]) for d in (A,B))
    print(f"{t} s: T {whole:.2e} (without the outlets {inner:.2e}), asymmetry {f[0][0][0]:.3g} K (partner {f[1][0][0]:.3g}), |Ux| {u[0]:.4f}/{v[0]:.4f} |Uy| {u[1]:.4f}/{v[1]:.4f} ({100*max(dv):.2f} %); peak T {s['peak_T']:.1f}/{r['peak_T']:.1f} K, heat {s['heat']:.5g}/{r['heat']:.5g}, flame {s['flame_mm']:.3f}/{r['flame_mm']:.3f} mm: {'pass' if good else 'FAIL'}")
print("STABILITY TEST:", "passes" if ok else "FAILS")
X

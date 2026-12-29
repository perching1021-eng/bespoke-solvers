import sys
sys.path.insert(0,'../oacc/cases/counterflow2d')
from pathlib import Path as P
from accuracy import state, errors, asymmetry, mesh, values
names="T CH4 O2 CO2 H2O CO OH NO".split(); t='0.1'
A,B,G2=P('G4-lin-co01'),P('../o022/runs/G4-lin-co005-co01'),P('G2-lin-co02')
cap=lambda q: dict(heat=.01,peak_T=.005,flame_mm=.1).get(q,.01)
S=lambda p: state([p],t,names)
a,b,g2=S(A),S(B),S(G2); step=errors(a,b)[0]
R={k:S(P(v)) for k,v in dict(o200='../o030/fin200-r4',o200r1='../o030/fin200',o100='../o030/fin100',tdac='tdac100').items()}
for name,ref in (('maxCo 0.05 to 20 ms, then 0.1 (host6), the finer start',b),('maxCo 0.1 throughout (lab-2)',a)):
    m=errors(g2,ref)[0]; e={k:errors(v,ref)[0] for k,v in R.items()}
    print(f"\nreference: {name}"); print("| at 0.1 s | mesh part | step part | u | b/2 | ours 200x80 | ours + u | bar min(e_OF, b) | e_OF (TDAC tutorial) |"); print("|---|---|---|---|---|---|---|---|---|")
    for q in m:
        u=m[q]+step[q]; o=e['o200'][q]; bar=min(e['tdac'][q],cap(q))
        print(f"| {q} | {m[q]:.1e} | {step[q]:.1e} | {u:.1e}{' **over**' if u>cap(q)/2 else ''} | {cap(q)/2:.2g} | {o:.1e} | {o+u:.1e} | {bar:.2g}{' **missed**' if o+u>bar else ''} | {e['tdac'][q]:.1e} |")
    print('ours 200x80 on 1 rank:',' '.join('%s %.1e'%(k,v) for k,v in e['o200r1'].items())); print('ours 100x40 (its own scored mesh is not this one):',' '.join('%s %.1e'%(k,v) for k,v in e['o100'].items()))
for r in (A,B): 
    m=mesh(r); print(r.name,'asymmetry [K] %.2g'%asymmetry(values(r,t,'T',m),m))

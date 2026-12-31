"""400x160 fields of the two starts, averaged onto 100x40: text files for a comparison with the reference; and their difference"""
import os
exec(open('REPO/results/a081/compare.py').read().split("for case in")[0])
R='REPO/results/o034/'
def co(v): return [sum(v[(j*4+b)*400+i*4+a] for b in range(4) for a in range(4))/16 for j in range(40) for i in range(100)]
for t in ('0.05','0.1','0.2'):
    A={}
    for w in ('base','f8'):
        A[w]={}
        for f in ('T','CH4','O2','CO2','H2O','U'):
            for k,v in field(f'{R}runs/400/fade-{w}/{t}/{f}').items(): A[w][k]=co(v)
        with open(f"{R}record/raw/ours-400x160-on-100x40-{'old' if w=='base' else 'new'}-first-step-{t}.txt",'w') as o:
            print('#',*A[w],file=o)
            for r in zip(*A[w].values()): print(*[f'{x:.6g}' for x in r],file=o)
    print(t,'old against new first step, averaged onto 100x40:',' '.join(f"{k} {rel(A['base'][k],A['f8'][k]):.1e}" for k in A['base']))

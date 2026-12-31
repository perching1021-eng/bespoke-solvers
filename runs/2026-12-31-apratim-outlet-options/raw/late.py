"""200x80, one reaction: the tutorial's outlet against zero gradient for T and species (O34_OWN), snapshots in runs/200/tut and runs/200/zg"""
exec(open('REPO/results/a081/compare.py').read().split("for case in")[0])
R='REPO/results/o034/runs/200/'
for t in ('0.1','0.2','0.3','0.5'):
    c={}
    for f in ('T','U','CO2','H2O','CH4'):
        x,y=field(f'{R}tut/{t}/{f}'),field(f'{R}zg/{t}/{f}')
        for k in x: c[k]=rel(x[k],y[k])
    print(t,' '.join(f'{k} {v:.1e}' for k,v in c.items()))

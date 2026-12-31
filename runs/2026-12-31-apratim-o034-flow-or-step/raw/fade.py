exec(open('REPO/results/a081/compare.py').read().split("for case in")[0])
R='REPO/results/o034/runs/400/'
for t in ('0.02','0.05','0.1','0.2'):
    c={}
    for f in ('T','U','CO2','H2O','CH4'):
        x,y=field(f'{R}fade-base/{t}/{f}'),field(f'{R}fade-f8/{t}/{f}')
        for k in x: c[k]=rel(x[k],y[k])
    print('400x160 old|new first step',t,' '.join(f'{k} {v:.1e}' for k,v in c.items()))

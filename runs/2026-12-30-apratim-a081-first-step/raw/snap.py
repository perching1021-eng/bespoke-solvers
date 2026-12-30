"""Same solver, mesh, rule: only the list of snapshot times differs (steps are cut to land on them). rms over range."""
exec(open('compare.py').read().split("for case in")[0])
def cmp(a,b,t):
    c={}
    for f in ('T','U','CO2','H2O','CH4'):
        x,y=field(f'{a}/out/{t}/{f}'),field(f'{b}/out/{t}/{f}')
        for k in x: c[k]=rel(x[k],y[k])
    return ' '.join(f'{k} {v:.1e}' for k,v in c.items())
L=[]
for n,nn in ((100,'100x40'),(200,'200x80'),(400,'400x160'),(800,'800x320')):
    for t in ('0.02','0.05','0.1'):
        o,w=f'full/one-{nn}/old',f'full/one-{nn}/new'; m,g=f'mesh/{n}/D1e-6',f'mesh/{n}/F0.125'
        if not os.path.exists(f'{o}/out/{t}'): continue
        print(nn,t,'\n   snapshots only, old rule:',cmp(o,m,t),'\n   snapshots only, new rule:',cmp(w,g,t),'\n   old->new, short list    :',cmp(o,w,t),'\n   old->new, long list     :',cmp(m,g,t))

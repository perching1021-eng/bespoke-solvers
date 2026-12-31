"""burst.py N RUN...: jumps of the inflow share at the outlets (rise of more than 0.1 within 0.1 ms, after 1 ms): time, from, to"""
import sys,numpy as np
from diff import D
n=sys.argv[1]
for r in sys.argv[2:]:
    a=np.loadtxt(f'{D}{n}/{r}.in'); t,s=a[:,0],a[:,1]; out=[]; i=np.searchsorted(t,1e-3)
    while i<len(t)-1:
        j=max(i+1,np.searchsorted(t,t[i]+1e-4)); w=s[i:j+1]
        if w.max()-s[i]>.1:
            e=min(len(t),np.searchsorted(t,t[i]+6e-4)); top=s[i:e].max(); out.append(f'{1e3*t[i]:.2f} ({s[i]:.2f}->{top:.2f})'); i=e
        else: i+=1
    print(n,f'{r:22s}',' '.join(out) or 'none',f'| last inflow {1e3*t[np.nonzero(s>0)[0][-1]]:.2f} ms | inflow volume 1 to 20 ms {1e3*np.sum(a[1:,2]*np.diff(t)*((t[1:]<.02)&(t[1:]>1e-3))):.3f} mm')

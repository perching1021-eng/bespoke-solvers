"""Different step lists at the same times: the second run is interpolated in ln t (cubic through its four nearest dumps); 'self' = error of that: every second dump of the first run left out."""
import sys,numpy as np
from diff import *
def at(t,x,q):
    k=int(np.clip(np.searchsorted(t,q)-2,0,len(t)-4)); s=np.log(t[k:k+4]); u=np.log(q); y=0
    for a in range(4): y=y+x[k+a]*np.prod([(u-s[b])/(s[a]-s[b]) for b in range(4) if b!=a])
    return y
n=int(sys.argv[1])
for a,b in zip(sys.argv[2::2],sys.argv[3::2]):
    t,x=load(n,a); s,y=load(n,b); print(n,a,'|',b)
    for q in (1e-4,1e-3,3e-3,5e-3,1e-2,2e-2,3e-2,5e-2,.07,.085):
        k=int(np.argmin(abs(np.log(t/q)))); q=t[k]
        o=np.array([i for i in range(len(t)) if (i-k)%2]); print(f'  {q:.2e}  {rel(x[k,0],at(s,y[:,0],q)):.1e}  (interpolation {rel(x[k,0],at(t[o],x[o,0],q)):.1e})')

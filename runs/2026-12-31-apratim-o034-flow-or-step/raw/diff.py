"""diff.py N A B [A B ...]: rms of the difference over the range of A's T (T) or over 1 m/s (u, v), at each dump"""
import sys,os
import numpy as np
D='REPO/results/o034/runs/'
def load(n,w,ny=None):
    m=n*(n*2//5); a=np.fromfile(f'{D}{n}/{w}.bin'); a=a[:len(a)//(3*m+1)*(3*m+1)].reshape(-1,3*m+1)
    return a[:,0],a[:,1:].reshape(len(a),3,n*2//5,n)
def rel(x,y): return np.sqrt(((x-y)**2).mean((-1,-2)))/np.ptp(x,axis=(-1,-2)).clip(1e-30)
def pair(n,a,b):
    t,x=load(n,a); s,y=load(n,b); k=min(len(t),len(s)); assert np.allclose(t[:k],s[:k],rtol=1e-9),(a,b)
    return t[:k],rel(x[:k,0],y[:k,0]),rel(x[:k,1],y[:k,1])
if __name__=='__main__':
    n=int(sys.argv[1]); P=list(zip(sys.argv[2::2],sys.argv[3::2])); R=[pair(n,*p) for p in P]
    print(n,'T over its range:',*[f'{a}|{b}' for a,b in P])
    for q in (1e-5,3e-5,1e-4,2e-4,5e-4,1e-3,2e-3,3e-3,5e-3,7e-3,1e-2,1.5e-2,2e-2,3e-2,5e-2,.07,.1,.15,.2):
        t=R[0][0]; k=int(np.argmin(abs(np.log(t/q))))
        if abs(np.log(t[k]/q))<.1: print(f'  {t[k]:8.2e}',*[f'{r[1][int(np.argmin(abs(np.log(r[0]/q))))]:9.1e}' for r in R])

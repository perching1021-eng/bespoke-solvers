import sys, numpy as np
def load(p):
    f=open(p); h=f.readline().split(); n,m,dt=int(h[0]),int(h[1]),float(h[2]); a=np.array([l.split() for l in f],float); return a[:,:m],a[:,m:2*m],a[:,2*m],dt
def greedy(Z,k):
    # Z scaled so that a distance (max norm) of 1 = one tolerance; every group has one representative
    left=np.arange(len(Z)); g=0; sizes=[]
    while len(left):
        d=np.abs(Z[left]-Z[left[0]]).max(1)<=k; g+=1; sizes.append(d.sum()); left=left[~d]
    return g,sizes
for p in sys.argv[1:]:
    Y,S,h,dt=load(p); m=Y.shape[1]; n=len(Y)
    A=np.full(m,1e-8); A[-1]=1e-3; sc=A+1e-2*np.abs(Y)
    s=S.copy()
    cp=1.3e3*1.2  # source of enthalpy [J/kg/s] to K/s, rough
    s[:,-1]/=cp
    # one mirror image out of each pair: identical to 1e-6 tolerances
    order=np.lexsort((Y[:,0],Y[:,-1])); keep=np.ones(n,bool)
    for a,b in zip(order,order[1:]):
        if keep[a] and np.abs((Y[a]-Y[b])/sc[a]).max()<1e-3: keep[b]=False
    out=[]
    for name,sel in (("all",np.ones(n,bool)),("without mirror images",keep)):
        I=np.where(sel)[0]; I=I[np.argsort(-Y[I,-1])]
        Zl=np.concatenate([Y[I]/sc[I]*0,Y[I]*0],1) # placeholder
        # scale with a log-like map so that differences are relative to the local value: asinh
        f=lambda V,A: np.arcsinh(1e-2*V/A)/1e-2
        Z=f(Y[I],A)
        res=[]
        for k in (0.5,1,2,4):
            # state only, then state and source*dt in units of the cell's own tolerance
            g1,_=greedy(Z,k)
            left=np.arange(len(I)); g=0
            while len(left):
                r=left[0]; d=(np.abs(Z[left]-Z[r]).max(1)<=k)&(np.abs(dt*(s[I][left]-s[I][r])/sc[I[r]]).max(1)<=k); g+=1; left=left[~d]
            res.append("k=%g: %d / %d"%(k,g1,g))
        out.append("%s %d cells: groups by state / by state and source: %s"%(name,len(I),"; ".join(res)))
    print(p.split('/')[-2],"dt %.2e | "%dt+" | ".join(out),flush=True)

#!/usr/bin/env python3
"""Sparsity and LU operation counts of a chemistry Jacobian (concentrations + T), from an OpenFOAM reactions file (O-024).
Usage: gri_sparsity.py $FOAM_TUTORIALS/combustion/reactingFoam/laminar/counterFlowFlame2D_GRI/constant/reactionsGRI"""
import re, sys
G = sys.argv[1]
s=open(G).read()
sp=re.search(r"\nspecies\s*\d*\s*\((.*?)\)\s*;",s,re.S).group(1).split() if re.search(r"\nspecies\s*\d*\s*\((.*?)\n\)",s,re.S) is None else re.search(r"\nspecies\s*\d*\s*\((.*?)\n\)",s,re.S).group(1).split()
idx={x:i for i,x in enumerate(sp)}; n=len(sp); print("species",n)
R=[]
for m in re.finditer(r"type\s+(\w+);\s*reaction\s+\"([^\"]+)\"",s):
    def side(t):
        out=[]
        for q in t.split(" + "):
            q=q.strip(); k=re.match(r"(\d*\.?\d*)(.+)",q)
            if q not in idx: q=k.group(2)
            out.append(idx[q])
        return out
    l,r=m.group(2).split(" = "); R.append((m.group(1),side(l),side(r)))
print("reactions",len(R))
def pattern(third,energy):
    N=n+(1 if energy else 0); P=[set([i]) for i in range(N)]
    for t,l,r in R:
        net=[x for x in set(l+r) if l.count(x)!=r.count(x)]
        dep=set(l)|(set() if t.startswith("irrev") else set(r))
        if third and ("ThirdBody" in t or "thirdBody" in t or "FallOff" in t): dep|=set(range(n))
        for i in net: P[i]|=dep
    if energy:
        for i in range(N): P[i].add(n); P[n].add(i)
    return P
def lu(P,order):
    pos={v:k for k,v in enumerate(order)}; N=len(P); A=[set(pos[j] for j in P[order[k]]) for k in range(N)]
    div=mul=0
    for k in range(N):
        U=[j for j in A[k] if j>k]
        for i in range(k+1,N):
            if k in A[i]: div+=1; mul+=len(U); A[i]|=set(U)
    return sum(map(len,A)),div,mul
def mindeg(P,last=()):
    N=len(P); rows=[set(p) for p in P]; left=set(range(N)); order=[]
    while left:
        c=[v for v in left if v not in last] or list(left)
        def mk(v): return (sum(1 for i in left if v in rows[i])-1)*(len(rows[v]&left)-1)
        v=min(c,key=lambda v:(mk(v),v)); U=rows[v]&left
        for i in left:
            if v in rows[i] and i!=v: rows[i]|=U
        order.append(v); left.discard(v)
    return order
for third in (False,True):
    P=pattern(third,True); N=len(P); nz=sum(map(len,P)); o=mindeg(P,(n,)); f,d,m=lu(P,o)
    dm=sum((N-k-1)**2 for k in range(N)); dd=N*(N-1)//2
    print(f"third-body derivatives {'in' if third else 'out'}: N={N} nnz={nz} ({100*nz/N/N:.1f} %), LU nnz={f} ({100*f/N/N:.1f} %), LU ops mul-sub={m} div={d}; dense mul-sub={dm}; ratio {dm/m:.1f}; triangular solve ops {2*f} vs dense {2*N*N}")
    print("  last 14 pivots:",[ (sp+['T'])[v] for v in o[-14:]])

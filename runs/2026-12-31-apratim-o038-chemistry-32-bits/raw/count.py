#!/usr/bin/env python3
"""Vector operations of one integration step of the GRI kernel (two stages), by part, from the mechanism alone; mirrors integrator.cpp's tables."""
import re, sys
s=open(sys.argv[1]).read()
h=re.search(r"species\s*(\d+)\s*\(",s); sp=s[h.end():].split()[:int(h[1])]; ix={a:i for i,a in enumerate(sp)}; n=len(sp); N=n+1
rx=[]
for m in re.finditer(r'type\s+(\w+);\s*\n\s*reaction\s+"([^"]+)"',s):
    side=lambda t:[ix[y] for x in t.split("+") for k,y in [re.match(r"(\d*)\s*(.*)",x.strip()).groups()] for _ in range(int(k or 1))] if t.strip() else []
    l,r=(side(t) for t in m[2].split("=")); rx.append((m[1],l,r))
print(n,"species",len(rx),"reactions",{t:sum(a[0]==t for a in rx) for t in {a[0] for a in rx}})
p=[{i,n} for i in range(n)]+[set(range(N))]; jt=net=0
for t,l,r in rx:
    rev="irreversible" not in t.lower(); nu={}
    for i in l: nu[i]=nu.get(i,0)-1
    for i in r: nu[i]=nu.get(i,0)+1
    ne=[i for i in nu if nu[i]]; net+=len(ne); cols=1+len(l)+(len(r) if rev else 0); jt+=len(ne)*cols
    for i in ne:
        p[i]|=set(l)|(set(r) if rev else set())
print("terms: net",net,"jacobian",jt,"pattern",sum(map(len,p)))
done=set(); order=[]; ms=div=0
for k in range(N):
    if k<n:
        c=lambda v:(sum(1 for j in p[v] if j not in done)-1)*(sum(1 for i in range(N) if i not in done and v in p[i])-1)
        b=min((v for v in range(n) if v not in done),key=lambda v:(c(v),v))
    else: b=n
    done.add(b); order.append(b); U=[j for j in p[b] if j not in done]
    for i in range(N):
        if i not in done and b in p[i]: p[i].update(U); ms+=len(U); div+=1
nnz=sum(map(len,p)); print("LU: nnz",nnz,"multiply-subtracts",ms,"multipliers",div,"; one solve:",nnz,"multiply-adds")

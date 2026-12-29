import sys; sys.path.insert(0,'../oacc/cases/counterflow2d')
from pathlib import Path as P
from accuracy import mesh, values, average
def g(n,t,f='T'):
    r=P('start/'+n); m=mesh(r); return average(values(r,t,f,m),m)
def d(a,b,rows): s=max(b)-min(b); v=[(x-y)**2 for j in rows for x,y in zip(a[j*100:j*100+100],b[j*100:j*100+100])]; return (sum(v)/len(v))**.5/s
print("rms difference of T over its range on 100x40: all rows / without the outer 2 mm at both outlets / without 4 mm")
for a,b in (("M4-co02","M4-co01"),("M4-co01","M4-co005"),("M4-co005","M4-co0025"),("M4-co01","M4-co0025"),("M2-co02","M2-co01"),("M2-co01","M2-co005"),("M2-co005","M4-co0025"),("M2-co005","M4-co005"),("M4-co01-Ulin","M4-co01")):
    print('%-14s %-10s'%(a,b),'  '.join('%s: %.1e %.1e %.1e'%(t,*[d(g(a,t),g(b,t),r) for r in (range(40),range(4,36),range(8,32))]) for t in ('0.002','0.004','0.006','0.008','0.01')))

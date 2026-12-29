import sys; sys.path.insert(0,'../oacc/cases/counterflow2d')
from pathlib import Path as P
from accuracy import mesh, values, average
def g(n,t,f='T'):
    r=P('start/'+n); m=mesh(r); return values(r,t,f,m),m
def blocks(v,m,to=(20,10)): return average(v,m,to)
runs="M2-co005 M4-co02 M4-co01 M4-co005 M4-co0025".split()
print("mean 293/T per ms"); 
for n in runs:
    s=[]
    for k in range(1,11):
        t='%g'%(k/1000); T,m=g(n,t); s.append(sum(293/x for x in T)/len(T))
    print('%-10s'%n,' '.join('%.4f'%x for x in s),'| increments',' '.join('%4.0f'%(1e4*(b-a)) for a,b in zip(s,s[1:])))
for a,b,t in (("M4-co01","M4-co005","0.008"),("M4-co02","M4-co0025","0.005")):
    A,m=g(a,t); B,_=g(b,t); d=[293/x-293/y for x,y in zip(A,B)]; D=blocks(d,m)
    print(f"100 x (293/T of {a} minus {b}) at {t}, 20 x 10 blocks, top row = top outlet")
    for j in reversed(range(10)): print(' '.join('%4.0f'%(100*x) for x in D[j*20:j*20+20]))
print("outlet: vertical velocity in the last row, top and bottom, extremes and the inflowing share of cells; asymmetry of T")
for n in runs:
    for t in ('0.002','0.004','0.006','0.008','0.01'):
        (ux,uy),m=g(n,t,'U'); T,_=g(n,t); nx,ny=m; top=uy[-nx:]; bot=[-x for x in uy[:nx]]
        asy=max(abs(T[j*nx+i]-T[(ny-1-j)*nx+i]) for j in range(ny//2) for i in range(nx))
        print('%-10s %s top %.2f..%.2f in %.0f%%  bottom %.2f..%.2f in %.0f%%  max|T asym| %.2g K; largest |u| %.2f'%(n,t,min(top),max(top),100*sum(x<0 for x in top)/nx,min(bot),max(bot),100*sum(x<0 for x in bot)/nx,asy,max((a*a+b*b)**.5 for a,b in zip(ux,uy))))

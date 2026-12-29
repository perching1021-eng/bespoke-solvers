# Stages each cell / 10x10 tile / column strip would need by itself against the global number: s ~ sqrt(D), D = mu(T)/rho ~ T * As sqrt(T)/(1+Ts/T) at constant p (mean W taken constant)
import sys, math
sys.path.insert(0,'../oacc/cases/counterflow2d')
from pathlib import Path as P
from accuracy import mesh, values
r=P('fin200'); m=mesh(r); nx,ny=m
f=lambda T: math.sqrt(T*math.sqrt(T)/(1+170.672/T))
for t in ('0.02','0.05','0.1','0.2','0.3','0.5'):
    s=[f(x) for x in values(r,t,'T',m)]; g=max(s)
    # RKL2: s^2+s-2 = 4 dt lam ; odd stages, at least 3; global number 11 on average
    n=lambda v,G=11: max(3,G*v/g)
    cell=sum(map(n,s))/len(s)
    tile=sum(n(max(s[j*nx+i] for j in range(b,b+10) for i in range(a,a+10))) for b in range(0,ny,10) for a in range(0,nx,10))/(nx*ny/100)
    col=sum(n(max(s[j*nx+i] for j in range(ny) for i in range(a,a+10))) for a in range(0,nx,10))/(nx/10)
    print(t,'mean stages over 11: cells %.2f, tiles of 10x10 %.2f, strips of 10 columns %.2f'%(cell/11,tile/11,col/11))

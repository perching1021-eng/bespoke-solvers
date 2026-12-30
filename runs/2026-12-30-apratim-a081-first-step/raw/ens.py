import re,math,sys
exec(open('compare.py').read().split("for case in")[0])
N='D2e-6 D1.1e-6 D1e-6 D0.9e-6 D0.5e-6 F0.5 F0.25 F0.15 F0.125 F0.1 F0.0625 F0.03125'.split()
nx,ny=400,160
for t in ('0.005','0.01','0.02'):
    A={n:field(f'ens/{n}/out/{t}/T')['T'] for n in N}; V={n:field(f'ens/{n}/out/{t}/U') for n in N}
    print(f"t={t}: rms of T against F0.03125 (smallest first step), share of the outlet faces' cells with inflow (south, north), and asymmetry of T")
    for n in N:
        v=V[n]['Uy']; s=sum(x>0 for x in v[:nx])/nx; no=sum(x<0 for x in v[-nx:])/nx
        T=A[n]; asym=max(abs(T[j*nx+i]-T[(ny-1-j)*nx+i]) for j in range(ny//2) for i in range(nx))
        print(f"   {n:9s} T {rel(A['F0.03125'],A[n]):.1e}  against D1e-6 {rel(A['D1e-6'],A[n]):.1e}  inflow {s:.2f} {no:.2f}  |v|max {max(map(abs,v)):.3f}  asym {asym:.2g} K")

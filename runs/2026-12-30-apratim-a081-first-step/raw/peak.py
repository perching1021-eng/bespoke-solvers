"""Largest error in three windows; and the first peak after step 1. One reaction."""
import sys; sys.argv,a=sys.argv[:1],sys.argv[1:]
sys.path.insert(0,sys.path[0]); from start import go
t=a[0]; meshes=[int(x) for x in a[1].split(',')]
print('rule            mesh      | step 1    | extreme up to 1e-5 | 1e-4 | end, at | steps')
for cfg in a[2:]:
    for nx in meshes:
        r=go(nx,nx*2//5,cfg,t)
        if r:
            S=r[1]; w=lambda T:max((abs(x[2]) for x in S if x[0]<=T*1.0001),default=0)
            m=max(S,key=lambda x:abs(x[2])); print(f"{cfg:15s} {nx}x{nx*2//5:<4d} | {S[0][2]:+.2e} | {w(1e-5):.2e} | {w(1e-4):.2e} | {m[2]:+.2e} {m[0]:.2e} | {len(S)}",flush=True)

# inflow.sh : share of the outlet flux that comes in, (sum|phi| - sum phi) / (2 sum|phi|), every 0.5 ms from 1 to 30 ms, for the first-step runs on 400x160 (function objects outNet, outAbs)
cd ~/bespoke-solvers/results/firststep; python3 -I - <<'P'
from pathlib import Path
import bisect
R={}
for n in ("m400-1e-6","m400-1e-7","m400-1e-8"):
    f=[Path(n)/"postProcessing"/k/"0/surfaceFieldValue.dat" for k in ("outNet","outAbs")]
    if not all(x.is_file() for x in f): continue
    a,b=([tuple(map(float,l.split())) for l in open(x) if not l.startswith("#")] for x in f)
    R[n]=[(t,(q-p)/2,(q+p)/2) for (t,p),(_,q) in zip(a,b)]
print("| t [ms] | "+" | ".join(f"{n[5:]}: in, out [1e-5 kg/s], share in" for n in R)+" |\n"+"|---"*(1+len(R))+"|")
for i in list(range(2,41))+list(range(42,61,2)):
    t=i*5e-4; row=[]
    for n,x in R.items():
        k=min(bisect.bisect([y[0] for y in x],t),len(x)-1); k=min((k,k-1),key=lambda j:abs(x[j][0]-t)); _,i_,o_=x[k]; row.append(f"{i_*1e5:.2f}, {o_*1e5:.2f}, {100*i_/(i_+o_):.0f} %")
    print(f"| {1e3*t:.1f} | "+" | ".join(row)+" |")
print("\nlast time with more than 1 % of the flux coming in:")
for n,x in R.items(): print(n, max((y[0] for y in x if y[1]>0.01*(y[1]+y[2])),default=None), "largest jump of the share between two lines (5 steps):", max(((abs(b[1]/(b[1]+b[2])-a[1]/(a[1]+a[2])),round(1e3*b[0],3)) for a,b in zip(x,x[1:]) if b[0]>2e-3)))
P

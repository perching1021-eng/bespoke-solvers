# burst8.sh : what the 1e-8 run on 400x160 did between 9.2 and 9.7 ms: step, Courant number, pressure iterations, continuity error, T range; next to 1e-7
cd ~/bespoke-solvers/results/firststep; for r in m400-1e-8 m400-1e-7; do echo "== $r"; f=$r/log.reactingFoam; python3 -I - "$f" <<'P'
import sys,re
t=None; rows=[]; cur={}
for l in open(sys.argv[1],errors="replace"):
    if l.startswith("Courant"): cur={"co":l.split()[-1]}
    elif l.startswith("deltaT"): cur["dt"]=l.split()[-1]
    elif l.startswith("Time ="): t=float(l.split()[2].rstrip("s")); cur["t"]=t; rows.append(cur)
    elif rows and l.startswith("GAMG") or l.startswith("PCG") or l.startswith("DICPCG"):
        m=re.search(r"Solving for (p\w*), Initial residual = (\S+), Final residual = (\S+), No Iterations (\d+)",l)
        if m: cur.setdefault("p",[]).append((m[2],m[4]))
    elif rows and "continuity errors" in l: cur["cont"]=re.sub(r".*sum local = ","",l.strip())
    elif rows and "min/max(T)" in l: cur["T"]=l.split("=")[-1].strip()
    if t and t>0.0125: break
s=[r for r in rows if "t" in r]; big=[(b["t"]-a["t"])/max(a["t"]-z["t"],1e-30) for z,a,b in zip(s,s[1:],s[2:])]
print("steps to 12.5 ms:",len(s)," largest cut of the step after 5 ms:",min(((q,round(1e3*r["t"],4)) for q,r in zip(big,s[2:]) if r["t"]>5e-3),default=None))
w=[r for r in s if 9.2e-3<r["t"]<9.75e-3]; k=max(1,len(w)//22)
for r in w[::k]: print(f"{1e3*r['t']:.4f} ms Co {r.get('co')} dt {r.get('dt')} p {r.get('p')} cont {r.get('cont')} T {r.get('T')}")
P
done

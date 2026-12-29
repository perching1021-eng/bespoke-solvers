cd ~/bespoke-solvers/results/a079; . ../o030/pre.sh 2>/dev/null || { cd ../o030; . ./pre.sh; cd ../a079; }
S=$PWD/solvers/counterflow2d
r(){ n=$1 np=$2 cpu=$3; shift 3; nice -n 19 taskset -c $cpu mpirun --bind-to none -np $np build/counterflow2d $S/config/one-reaction.ini $S/config/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI elements=1 out=$PWD/$n "$@" > $n.log 2>&1 < /dev/null; }
( r b200 4 30-33 nx=200 ny=80; r x200 4 30-33 nx=200 ny=80 pressure_abs=1e-3 ) & ( r y200 4 34-37 nx=200 ny=80 pressure_abs=1e-2; r z200 4 34-37 nx=200 ny=80 pressure_tol=1e-4 ) & wait
cat > cmp.py <<'X'
import sys,os
def rd(p):
    t=open(p).read(); i=t.index('(\n',t.index('internalField'))+2; b=t[i:t.index('\n)',i)].split('\n')
    return [[float(v) for v in x.strip('()').split()] for x in b]
G="T U CH4 O2 CO2 H2O CO OH".split()
for spec in sys.argv[1:]:
    a,b=spec.split(':')
    for t in ("0.1","0.2","0.3","0.5"):
        e={}
        for f in sorted(os.listdir(f"{a}/{t}")):
            if f=="chemistry.txt": continue
            x,y=rd(f"{a}/{t}/{f}"),rd(f"{b}/{t}/{f}")
            for c in range(2 if f=="U" else 1):
                p,q=[v[c] for v in x],[v[c] for v in y]; s=max(p)-min(p)
                if s>0: e[f+("xy"[c] if f=="U" else "")]=(sum((m-n)**2 for m,n in zip(p,q))/len(p))**.5/s
        g={k:v for k,v in e.items() if k.rstrip("xy") in G}; k=max(g,key=g.get); w=max(e,key=e.get)
        print(f"{b} against {a} at {t}: gated at most {g[k]:.1e} ({k}); all fields {e[w]:.1e} ({w})")
X
python3 -I cmp.py b200:x200 b200:y200 b200:z200
for n in b200 x200 y200 z200; do echo "$n $(grep '^END' $n.log | grep -oE 'iterations.*') | $(grep '^LARGEST' $n.log | grep -oE 'N [^;]*')  | pressure $(grep '^END' $n.log | grep -oE 'pressure [0-9.]+')"; grep -E '^[0-9]+ t ' $n.log | awk '{for(i=1;i<=NF;i++)if($i=="its")s=s" "$(i+1)} END{print "   its at the printed steps:"s}' | cut -c1-200; done

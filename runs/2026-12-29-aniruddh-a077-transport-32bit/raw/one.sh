# One reaction: 32-bit transport (v-all) against 64-bit (v-cold), same settings, three meshes; nothing is kept there, so runs repeat to round-off
cd ~/bespoke-solvers/results/o030; . ./pre.sh; mkdir -p ../one; cd ../one; G1=$WM_PROJECT_DIR/tutorials/combustion/reactingFoam/laminar/counterFlowFlame2D/constant; ls $G1
r(){ n=$1 v=$2 np=$3 cpu=$4; shift 4; C=$PWD/../$v/solvers/counterflow2d; nice -n 19 taskset -c $cpu mpirun --bind-to none -np $np $PWD/../$v/build/counterflow2d $C/config/one-reaction.ini reactions=$C/tests/data/one-reaction/reactions thermo=$C/tests/data/one-reaction/thermo out=$PWD/$n elements=1 "$@" > $n.log 2>&1 < /dev/null; echo "$n rc $? $(grep '^END' $n.log | cut -c1-60) $(grep -h '^LARGEST' $n.log | cut -c86-260)"; }
(r a100 v-cold 1 20; r b100 v-all 1 20; r a200 v-cold 1 20 nx=200 ny=80) & (r b200 v-all 1 21 nx=200 ny=80) & r a400 v-cold 3 22,23,24 nx=400 ny=160 & r b400 v-all 3 25,26,27 nx=400 ny=160 & wait
python3 - <<'P'
import os
def rd(p):
    t=open(p).read(); i=t.index('(\n')+2; return [float(x) for x in t[i:t.index('\n)',i)].split()]
for n in ("100","200","400"):
    for t in ("0.02","0.05","0.1","0.2","0.3","0.5"):
        e={}
        for f in sorted(os.listdir(f"a{n}/{t}")):
            if f in ("U","chemistry.txt"): continue
            x,y=rd(f"a{n}/{t}/{f}"),rd(f"b{n}/{t}/{f}"); s=max(x)-min(x)
            if s>0: e[f]=((sum((p-q)**2 for p,q in zip(x,y))/len(x))**.5/s, max(abs(p-q) for p,q in zip(x,y))/s)
        print(n,t,' '.join("%s %.1e/%.1e"%(k,*v) for k,v in e.items()))
P

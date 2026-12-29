# A-076 (v76) and A-076 + A-077 (v77 = the settings to be frozen), without kept matrices: build with -Werror, ctest, slow ignition, accuracy on 100x40 and 200x80; one reaction against main. No 400x160 with GRI: that is a scored run (after the freeze). Package 1, reference paused.
cd ~/bespoke-solvers/results/o030; . ./pre.sh; export HWLOC_COMPONENTS=-cuda,-nvml,-opencl
A=$(echo $(pgrep -u $(id -u) reactingFoamBal)); trap 'kill -CONT $A; echo "$(date -u +%H:%M) reference goes on"' EXIT; echo "$(date -u +%H:%M) pausing $(echo $A | wc -w) ranks"; kill -STOP $A
F=$PWD/../fin
for d in v76 v77; do ( cd $F/$d && cmake -S solvers/counterflow2d -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS=-Werror -DCF2D_COMMIT=$(cat COMMIT) > cm.log 2>&1 < /dev/null && taskset -c 10-19 cmake --build build -j5 > mk.log 2>&1 < /dev/null; echo "$d build $? $(cat COMMIT | cut -c1-8)"; grep error mk.log | head -3 ) & done; wait %1 %2 2>/dev/null; wait
f(){ n=$1 np=$2 cpu=$3 v=$4; shift 4; C=$F/$v/solvers/counterflow2d/config; taskset -c $cpu mpirun --bind-to none -np $np $F/$v/build/counterflow2d $C/one-reaction.ini $C/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI out=$PWD/$n elements=1 "$@" > $n.log 2>&1 < /dev/null; }
f e200 1 10 v77 nx=200 ny=80 & f d200 1 11 v76 nx=200 ny=80 & (f e100 1 12 v77; f d100 1 12 v76) &
(taskset -c 13-16 python3 $F/v77/solvers/counterflow2d/tools/slow_ignition.py $F/v77/build/counterflow2d $G/reactionsGRI $G/thermo.compressibleGasGRI > e-ign.out 2>&1; echo "ignition rc $?"
 for d in v76 v77; do taskset -c 13-16 ctest --test-dir $F/$d/build -j2 > $F/$d/ct.log 2>&1 < /dev/null; done; f e200-r4 4 13-16 v77 nx=200 ny=80) &
G1=$WM_PROJECT_DIR/tutorials/combustion/reactingFoam/laminar/counterFlowFlame2D/constant
o(){ n=$1 cpu=$2 d=$3; shift 3; C=$d/solvers/counterflow2d; taskset -c $cpu mpirun --bind-to none -np 1 $d/build/counterflow2d $C/config/one-reaction.ini reactions=$C/tests/data/one-reaction/reactions thermo=$C/tests/data/one-reaction/thermo out=$PWD/$n elements=1 "$@" > $n.log 2>&1 < /dev/null; }
for x in "main $PWD/../ser6/v-main 17" "76 $F/v76 18" "77 $F/v77 19"; do set -- $x; (o one-$1-100 $3 $2; o one-$1-200 $3 $2 nx=200 ny=80) & done; wait
kill -CONT $A
grep "tests passed" $F/v76/ct.log $F/v77/ct.log; cat e-ign.out
taskset -c 18 python3 cmpt.py tight100:d100 tight100:e100 tight200:d200 tight200:e200 tight200:e200-r4
for x in d100 e100 d200 e200 e200-r4; do echo "$x $(grep -oE 'cells integrated [0-9.]* %' $x.log) $(grep -h '^LARGEST' $x.log | cut -c60-300) $(grep '^END' $x.log | cut -c1-60)"; done
python3 - <<'P'
import os
def rd(p):
    t=open(p).read(); i=t.index('(\n')+2; return [float(x) for x in t[i:t.index('\n)',i)].split()]
for v in ("76","77"):
  for n in ("100","200"):
    for t in ("0.1","0.2","0.3","0.5"):
        e={}
        for f in sorted(os.listdir(f"one-main-{n}/{t}")):
            if f in ("U","chemistry.txt"): continue
            x,y=rd(f"one-main-{n}/{t}/{f}"),rd(f"one-{v}-{n}/{t}/{f}"); s=max(x)-min(x)
            if s>0: e[f]=((sum((p-q)**2 for p,q in zip(x,y))/len(x))**.5/s, max(abs(p-q) for p,q in zip(x,y))/s)
        k=max(e,key=lambda k:e[k][0]); print("one reaction, main against",v,n,t,"largest rms %.1e (%s), largest single cell %.1e"%(e[k][0],k,max(x[1] for x in e.values())))
P
grep -h "^SETTINGS" one-77-200.log | cut -c1-1100

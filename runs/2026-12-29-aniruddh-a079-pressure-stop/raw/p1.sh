cd ~/bespoke-solvers/results/a079; . ../o030/pre.sh 2>/dev/null || { cd ../o030; . ./pre.sh; cd ../a079; }
S=$PWD/solvers/counterflow2d; cmake -S $S -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS=-Werror -DCF2D_COMMIT=a079 > cm.log 2>&1 < /dev/null && nice -n 19 taskset -c 30-37 cmake --build build -j8 > mk.log 2>&1 < /dev/null; echo "build $?"; grep -E 'error' mk.log | head -5
r(){ n=$1 np=$2 cpu=$3; shift 3; nice -n 19 taskset -c $cpu mpirun --bind-to none -np $np build/counterflow2d $S/config/one-reaction.ini $S/config/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI elements=1 out=$PWD/$n "$@" > $n.log 2>&1 < /dev/null; }
r s100 2 30,31 pressure_study=1 & r s200 6 32-37 nx=200 ny=80 pressure_study=1 & wait
for n in s100 s200; do grep '^END' $n.log | grep -oE 'per step.*'; python3 -I - $n.log <<'X'
import sys,math
r=[list(map(float,l.split()[1:])) for l in open(sys.argv[1]) if l.startswith("PSTUDY")]
med=lambda v:sorted(v)[len(v)//2] if v else float('nan')
print("  time        steps  its   div err at x=0 [1/s]  first residual / |f| with the last 1, 2, 3, 4 solutions")
for a,b in ((0,.002),(.002,.02),(.02,.1),(.1,.2),(.2,.3),(.3,.4),(.4,.51)):
    s=[x for x in r if a<=x[1]<b]
    if s: print(f"  {a:5g}-{b:<5g} {len(s):5d} {sum(x[2] for x in s)/len(s):5.1f}  {med([x[3] for x in s]):.2e}   "+"  ".join(f"{med([x[4+k] for x in s]):.1e}" for k in range(4)))
X
done

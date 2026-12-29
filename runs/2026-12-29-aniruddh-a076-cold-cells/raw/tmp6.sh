cd ~/bespoke-solvers/results/o030; . ./pre.sh; cd ..; f=v-temp/solvers/counterflow2d/src/flow/solver.cpp; sed -i 's/T\[size_t(at(i, j))\] < num_.quiet/T[k0 + i] < num_.quiet/' $f
( cd v-temp && nice -n 19 cmake -S solvers/counterflow2d -B build > cm.log 2>&1 < /dev/null && nice -n 19 taskset -c 20-27 cmake --build build -j8 --target counterflow2d > mk.log 2>&1 < /dev/null; echo build $?; grep error mk.log | head -3 )
cd mix/v; B=$PWD/../../v-temp/build/counterflow2d; C=$PWD/../../v-temp/solvers/counterflow2d/config
r(){ n=$1 cpu=$2 T=$3 end=$4; shift 4; nice -n 19 taskset -c $cpu mpirun --bind-to none -np 1 $B $C/one-reaction.ini $C/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI \
 "fuel=CH4 1" "outlet=O2 0.23 N2 0.77" air_temperature=$T outlet_temperature=$T t_start=$T snapshots=$end report_every=1 "$@" > $n.log 2>&1 < /dev/null; }
f(){ n=$1 cpu=$2; shift 2; nice -n 19 taskset -c $cpu mpirun --bind-to none -np 1 $B $C/one-reaction.ini $C/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI out=../../o030/$n nx=200 ny=80 "$@" > ../../o030/$n.log 2>&1 < /dev/null; }
(r 1200-t800-m16 8 1200 0.032 quiet=800 keep_quiet=16; r 1300-t800-m16 8 1300 0.0115 quiet=800 keep_quiet=16) & (r 1200-t800-m1000 9 1200 0.032 quiet=800 keep_quiet=1000; r 1300-t800-m1000 9 1300 0.0115 quiet=800 keep_quiet=1000) &
f t800m16 20 quiet=800 keep_quiet=16 & f t800m1000 21 quiet=800 keep_quiet=1000 & wait
python3 - <<'P'
import re
for T in (1300,1200):
    ref=None
    for n in ("k0","lu","t800-m16","t800-m1000"):
        t=open(f"{T}-{n}.log").read()
        p=[(float(a),float(b)) for a,b in re.findall(r"^\d+ t (\S+) dt \S+ Tmax (\S+)",t,re.M)]
        lit=next((a+(b-a)*(T+400-x)/(y-x) for (a,x),(b,y) in zip(p,p[1:]) if x<T+400<=y),None); ref=ref or lit
        print(T,"%-12s"%n,"%+.2e"%(lit/ref-1),re.search(r"cells integrated (\S+) %; steps per integrated cell (\S+),",t).groups())
P
cd ../../o030; for n in kp3-200 qe3 t800m16 t800m1000; do echo "$n $(grep -oE 'cells integrated [0-9.]* %; steps per integrated cell [0-9.]*' $n.log | awk '{print $3, $9, $3*$9}')"; done; python3 cmpt.py tight200:t800m16

cd ~/bespoke-solvers/results/o030; . ./pre.sh; cd ../mix/v; B=$PWD/../../v-quiet/build/counterflow2d; C=$PWD/../../v-quiet/solvers/counterflow2d/config
r(){ n=$1 cpu=$2 T=$3 end=$4; shift 4; nice -n 19 taskset -c $cpu mpirun --bind-to none -np 1 $B $C/one-reaction.ini $C/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI \
 "fuel=CH4 1" "outlet=O2 0.23 N2 0.77" air_temperature=$T outlet_temperature=$T t_start=$T snapshots=$end report_every=1 "$@" > $n.log 2>&1 < /dev/null; }
f(){ n=$1 cpu=$2; shift 2; nice -n 19 taskset -c $cpu mpirun --bind-to none -np 1 $B $C/one-reaction.ini $C/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI out=../../o030/$n nx=200 ny=80 "$@" > ../../o030/$n.log 2>&1 < /dev/null; }
(r 1200-q1e-3-m64 8 1200 0.032 quiet=1e-3 keep_quiet=64; r 1200-q1e-3-m1000 8 1200 0.032 quiet=1e-3 keep_quiet=1000) & (r 1300-q1e-3-m64 9 1300 0.0115 quiet=1e-3 keep_quiet=64;  r 1300-q1e-3-m1000 9 1300 0.0115 quiet=1e-3 keep_quiet=1000; r 1200-q1e-5-m1000 9 1200 0.032 quiet=1e-5 keep_quiet=1000) &
f qe3m64 20 quiet=1e-3 keep_quiet=64 & f qe3m1000 21 quiet=1e-3 keep_quiet=1000 & f qe5m1000 22 quiet=1e-5 keep_quiet=1000 & wait
python3 - <<'P'
import re
for T,ns in ((1300,("k0","lu","q1e-3-m16","q1e-3-m64","q1e-3-m1000")),(1200,("k0","lu","q1e-3-m16","q1e-3-m64","q1e-3-m1000","q1e-5-m1000"))):
    ref=None
    for n in ns:
        t=open(f"{T}-{n}.log").read()
        p=[(float(a),float(b)) for a,b in re.findall(r"^\d+ t (\S+) dt \S+ Tmax (\S+)",t,re.M)]
        lit=next((a+(b-a)*(T+400-x)/(y-x) for (a,x),(b,y) in zip(p,p[1:]) if x<T+400<=y),None); ref=ref or lit
        print(T,"%-12s"%n,"%+.2e"%(lit/ref-1),re.search(r"cells integrated (\S+) %; steps per integrated cell (\S+),",t).groups())
P
cd ../../o030; for n in kp3-200 qe3 qe3m64 qe3m1000 qe5m1000; do echo "$n $(grep -oE 'cells integrated [0-9.]* %; steps per integrated cell [0-9.]*' $n.log | awk '{print $3, $9, $3*$9}')"; done

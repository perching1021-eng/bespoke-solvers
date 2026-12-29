# mix2 with small `quiet` and keep_quiet 16; and what each setting saves in the real flame on 200x80
cd ~/bespoke-solvers/results/o030; . ./pre.sh; cd ../mix/v; B=$PWD/../../v-quiet/build/counterflow2d; C=$PWD/../../v-quiet/solvers/counterflow2d/config
r(){ n=$1 cpu=$2 T=$3 end=$4; shift 4; nice -n 19 taskset -c $cpu mpirun --bind-to none -np 1 $B $C/one-reaction.ini $C/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI \
 "fuel=CH4 1" "outlet=O2 0.23 N2 0.77" air_temperature=$T outlet_temperature=$T t_start=$T snapshots=$end report_every=1 "$@" > $n.log 2>&1 < /dev/null; }
s(){ cpu=$1 T=$2 end=$3; for q in 1e-2 1e-3 1e-4 1e-5; do r $T-q$q-m16 $cpu $T $end quiet=$q keep_quiet=16; done; }
f(){ n=$1 cpu=$2; shift 2; nice -n 19 taskset -c $cpu mpirun --bind-to none -np 1 $B $C/one-reaction.ini $C/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI out=../../o030/$n nx=200 ny=80 keep_quiet=16 "$@" > ../../o030/$n.log 2>&1 < /dev/null; }
s 8 1400 0.0055 & s 9 1300 0.0115 & s 28 1200 0.032 & f qe2 20 quiet=1e-2 & f qe3 21 quiet=1e-3 & f qe4 22 quiet=1e-4 & f qe5 23 quiet=1e-5 & wait
python3 - <<'P'
import re
for T in (1400,1300,1200):
    ref=None
    for n in ("k0","k1","lu","q0.1-m16","q1e-2-m16","q1e-3-m16","q1e-4-m16","q1e-5-m16"):
        t=open(f"{T}-{n}.log").read()
        p=[(float(a),float(b)) for a,b in re.findall(r"^\d+ t (\S+) dt \S+ Tmax (\S+)",t,re.M)]
        lit=next((a+(b-a)*(T+400-x)/(y-x) for (a,x),(b,y) in zip(p,p[1:]) if x<T+400<=y),None); ref=ref or lit
        print(T,"%-10s"%n,"%.6f"%lit,"%+.2e"%(lit/ref-1),re.search(r"cells integrated (\S+) %; steps per integrated cell (\S+),",t).groups())
P
cd ../../o030; for n in kp3-200 qb200 qe2 qe3 qe4 qe5; do echo "$n $(grep -oE 'cells integrated [0-9.]* %; steps per integrated cell [0-9.]*' $n.log)"; done; python3 cmpt.py tight200:qe2 tight200:qe3

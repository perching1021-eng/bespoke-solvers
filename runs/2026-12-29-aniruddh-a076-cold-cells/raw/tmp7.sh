cd ~/bespoke-solvers/results/o030; . ./pre.sh; cd ../mix/v; B=$PWD/../../v-temp/build/counterflow2d; C=$PWD/../../v-temp/solvers/counterflow2d/config
r(){ n=$1 cpu=$2 T=$3 end=$4; shift 4; nice -n 19 taskset -c $cpu mpirun --bind-to none -np 1 $B $C/one-reaction.ini $C/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI \
 "fuel=CH4 1" "outlet=O2 0.23 N2 0.77" air_temperature=$T outlet_temperature=$T t_start=$T snapshots=$end report_every=1 "$@" > $n.log 2>&1 < /dev/null; }
f(){ n=$1 cpu=$2; shift 2; nice -n 19 taskset -c $cpu mpirun --bind-to none -np 1 $B $C/one-reaction.ini $C/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI out=../../o030/$n "$@" > ../../o030/$n.log 2>&1 < /dev/null; }
t(){ cpu=$1 T=$2 end=$3; shift 3; for l in $*; do r $T-t$l-m16 $cpu $T $end quiet=$l keep_quiet=16; done; }
(r 1250-k0 8 1250 0.022 keep_rate=0 keep_lu=0; r 1250-lu 8 1250 0.022 quiet=0) & (t 9 1250 0.022 600 800 1000) & (t 28 1200 0.032 600 1000; t 28 1400 0.0055 800 1000) & (t 29 1300 0.0115 600 1000)&
f t600m16 20 nx=200 ny=80 quiet=600 keep_quiet=16 & f t1000m16 21 nx=200 ny=80 quiet=1000 keep_quiet=16 & (f t800m16-100 22 quiet=800 keep_quiet=16; f t1000m16-100 22 quiet=1000 keep_quiet=16)& wait
python3 - <<'P'
import re,os
for T in (1400,1300,1250,1200):
    ref=None
    for n in ("k0","k1","lu","t600-m16","t800-m16","t1000-m16"):
        if not os.path.exists(f"{T}-{n}.log"): continue
        t=open(f"{T}-{n}.log").read()
        p=[(float(a),float(b)) for a,b in re.findall(r"^\d+ t (\S+) dt \S+ Tmax (\S+)",t,re.M)]
        lit=next((a+(b-a)*(T+400-x)/(y-x) for (a,x),(b,y) in zip(p,p[1:]) if x<T+400<=y),None); ref=ref or lit
        print(T,"%-12s"%n,lit and "%.6f %+.2e"%(lit,lit/ref-1),re.search(r"cells integrated (\S+) %; steps per integrated cell (\S+),",t).groups())
P
cd ../../o030; for n in kp3-100 t800m16-100 t1000m16-100 kp3-200 t600m16 t800m16 t1000m16; do echo "$n $(grep -oE 'cells integrated [0-9.]* %; steps per integrated cell [0-9.]*' $n.log | awk '{print $3, $9, $3*$9}')"; done
python3 cmpt.py tight100:kp3-100 tight100:t800m16-100 tight100:t1000m16-100 tight200:t600m16 tight200:t1000m16

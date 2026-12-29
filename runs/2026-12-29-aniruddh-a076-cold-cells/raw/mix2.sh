# Slow ignition WITH transport (see mix.sh): time of ignition (Tmax = T0 + 400 K) for each setting against every cell integrated every step. 100x40, 1 rank.
cd ~/bespoke-solvers/results/o030; . ./pre.sh; mkdir -p ../mix/v; cd ../mix/v; B=$PWD/../../v-quiet/build/counterflow2d; C=$PWD/../../v-quiet/solvers/counterflow2d/config
r(){ n=$1 cpu=$2 T=$3 end=$4; shift 4; nice -n 19 taskset -c $cpu mpirun --bind-to none -np 1 $B $C/one-reaction.ini $C/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI \
 "fuel=CH4 1" "outlet=O2 0.23 N2 0.77" air_temperature=$T outlet_temperature=$T t_start=$T snapshots=$end report_every=1 "$@" > $n.log 2>&1 < /dev/null; }
s(){ cpu=$1 T=$2 end=$3 pre=$4; r $T-k0 $cpu $T $end keep_rate=0 keep_lu=0; r $T-k1 $cpu $T $end keep_lu=0; r $T-lu $cpu $T $end; for q in 0.1 1; do for m in 4 16; do r $T-q$q-m$m $cpu $T $end quiet=$q keep_quiet=$m; done; done
 r $T-half $cpu $T $end keep_rate=0 keep_lu=0 courant=0.2; r $T-pre-lu $cpu $T $pre; r $T-pre-q0.1-m16 $cpu $T $pre quiet=0.1 keep_quiet=16; r $T-pre-q1-m16 $cpu $T $pre quiet=1 keep_quiet=16; }
s 8 1400 0.0055 0.0032 & s 9 1300 0.0115 0.0078 & s 28 1200 0.032 0.023 & s 29 1100 0.12 0.08 & wait
python3 - <<'P'
import re
for T in (1400,1300,1200,1100):
    ref=None
    for n in ("k0","half","k1","lu","q0.1-m4","q0.1-m16","q1-m4","q1-m16","pre-lu","pre-q0.1-m16","pre-q1-m16"):
        t=open(f"{T}-{n}.log").read()
        p=[(float(a),float(b),float(c)) for a,b,c in re.findall(r"^\d+ t (\S+) dt \S+ Tmax (\S+) heat (\S+)",t,re.M)]
        lit=None
        for (a,x,_),(b,y,_) in zip(p,p[1:]):
            if x<T+400<=y: lit=a+(b-a)*(T+400-x)/(y-x); break
        if n=="k0": ref=lit
        c=re.search(r"cells integrated (\S+) %; steps per integrated cell (\S+),",t)
        print(T,"%-13s"%n,"lit at",lit and "%.6f"%lit,"change",None if not (lit and ref) else "%+.2e"%(lit/ref-1),"integrated %, steps/cell",c and c.groups(),"steps",len(p),"end",p[-1])
P

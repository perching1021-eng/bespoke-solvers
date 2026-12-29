# Slow ignition: stoichiometric CH4/air fills the domain at T0 and enters slowly at T0 through both inlets; it lights by itself after a delay.
# Reference: every cell integrated every step. Which settings move the time of ignition (T0 + 400 K)? 20x10 cells are enough, nothing depends on the mesh.
cd ~/bespoke-solvers/results/o030; . ./pre.sh; mkdir -p ../ign; cd ../ign; B=$PWD/../v-quiet/build/counterflow2d; C=$PWD/../v-quiet/solvers/counterflow2d/config
M="CH4 0.0552 O2 0.2201 N2 0.7247"
r(){ n=$1 cpu=$2 T=$3 end=$4; shift 4; nice -n 19 taskset -c $cpu mpirun --bind-to none -np 1 $B $C/one-reaction.ini $C/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI \
 nx=20 ny=10 "fuel=$M" "air=$M" "outlet=$M" fuel_velocity=0.01 air_velocity=0.01 fuel_temperature=$T air_temperature=$T outlet_temperature=$T t_start=$T dt_max=1.4e-4 snapshots=$end report_every=1 "$@" > $n.log 2>&1 < /dev/null; }
s(){ cpu=$1 T=$2 end=$3; r i$T-k0 $cpu $T $end keep_rate=0 keep_lu=0; r i$T-k1 $cpu $T $end keep_lu=0; r i$T-lu $cpu $T $end; for q in 0.1 1; do for m in 4 16; do r i$T-q$q-m$m $cpu $T $end quiet=$q keep_quiet=$m; done; done; }
s 8 1400 0.0042 & s 9 1200 0.049 & s 28 1100 0.245 & wait
python3 - <<'P'
import glob,re
for T in (1400,1200,1100):
    ref=None
    for n in ("k0","k1","lu","q0.1-m4","q0.1-m16","q1-m4","q1-m16"):
        try: t=open(f"i{T}-{n}.log").read()
        except OSError: continue
        p=[(float(a),float(b)) for a,b in re.findall(r"^\d+ t (\S+) dt \S+ Tmax (\S+)",t,re.M)]
        lit=None
        for (a,x),(b,y) in zip(p,p[1:]):
            if x<T+400<=y: lit=a+(b-a)*(T+400-x)/(y-x); break
        ref=ref or lit
        c=re.search(r"cells integrated (\S+) %; steps per integrated cell (\S+),",t)
        print(T,n,"lit at",lit,"change",None if not (lit and ref) else "%.2e"%(lit/ref-1),"integrated",c and c.groups(), "last T", p[-1] if p else t[-200:])
P

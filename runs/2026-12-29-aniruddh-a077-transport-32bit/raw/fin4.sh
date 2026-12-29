# the final set and A-076 alone: build, ctest, accuracy on both meshes (1 and 4 ranks), ignition with transport
cd ~/bespoke-solvers/results/o030; . ./pre.sh; cd ..
for d in v-cold v-all; do ( cd $d && nice -n 19 cmake -S solvers/counterflow2d -B build -DCMAKE_CXX_FLAGS=-Werror > cm.log 2>&1 < /dev/null && nice -n 19 taskset -c 20-27 cmake --build build -j8 > mk.log 2>&1 < /dev/null; echo "$d build $?"; grep error mk.log | head -3 ); done
cd o030
f(){ n=$1 np=$2 cpu=$3 v=$4; shift 4; C=$PWD/../$v/solvers/counterflow2d/config; nice -n 19 taskset -c $cpu mpirun --bind-to none -np $np $PWD/../$v/build/counterflow2d $C/one-reaction.ini $C/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI out=$PWD/$n elements=1 "$@" > $n.log 2>&1 < /dev/null; }
m(){ v=$1 n=$2 T=$3 end=$4; C=$PWD/../$v/solvers/counterflow2d/config; nice -n 19 taskset -c 9 mpirun --bind-to none -np 1 $PWD/../$v/build/counterflow2d $C/one-reaction.ini $C/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI \
 "fuel=CH4 1" "outlet=O2 0.23 N2 0.77" air_temperature=$T outlet_temperature=$T t_start=$T snapshots=$end report_every=1 > ../mix/v/$n.log 2>&1 < /dev/null; }
f fin200 1 28 v-all nx=200 ny=80 & f fin200-r4 4 20-23 v-all nx=200 ny=80 & f cold200 1 29 v-cold nx=200 ny=80 & (f fin100 1 8 v-all; f cold100 1 8 v-cold) &
(for x in "1400 0.0055" "1300 0.0115" "1250 0.022" "1200 0.032"; do set -- $x; m v-all $1-all $1 $2; done; for d in v-cold v-all; do nice -n 19 taskset -c 24-27 ctest --test-dir ../$d/build -j2 > ../$d/ct.log 2>&1 < /dev/null; done) & wait
grep "tests passed" ../v-cold/ct.log ../v-all/ct.log
python3 cmpt.py tight100:cold100 tight100:fin100 tight200:cold200 tight200:fin200 tight200:fin200-r4
for f in cold100 fin100 cold200 fin200 fin200-r4; do echo "$f $(grep -oE 'cells integrated [0-9.]* %' $f.log) $(grep -h '^LARGEST' $f.log | cut -c60-300)"; done
python3 - <<'P'
import re
for T in (1400,1300,1250,1200):
    ref=None
    for n in ("k0","all"):
        t=open(f"../mix/v/{T}-{n}.log").read()
        p=[(float(a),float(b)) for a,b in re.findall(r"^\d+ t (\S+) dt \S+ Tmax (\S+)",t,re.M)]
        lit=next((a+(b-a)*(T+400-x)/(y-x) for (a,x),(b,y) in zip(p,p[1:]) if x<T+400<=y),None); ref=ref or lit
        print(T,n,lit and "%.6f %+.2e"%(lit,lit/ref-1))
P

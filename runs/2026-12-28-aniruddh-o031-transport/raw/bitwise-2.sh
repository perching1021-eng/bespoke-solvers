cd ~/bespoke-solvers/results/o030; . ./pre.sh; cd ..
i=0; for d in o031s o031q; do (cd $d; c=$((i*4)); nice -n 19 cmake -S solvers/counterflow2d -B build -DCMAKE_CXX_FLAGS=-Werror > cm.log 2>&1 < /dev/null; nice -n 19 taskset -c $c-$((c+3)) cmake --build build -j4 < /dev/null 2>&1 | grep -E "warning|error|Error"; nice -n 19 taskset -c $c-$((c+3)) ctest --test-dir build --output-on-failure < /dev/null 2>&1 | grep "tests passed\|FAIL" | sed "s/^/$d /") & i=$((i+1)); done; wait
cd stk
r(){ n=$1 cpu=$2 np=$3 B=../$4 cfg=../$4/solvers/counterflow2d/config; shift 4; nice -n 19 taskset -c $cpu mpirun --bind-to none -np $np $B/build/counterflow2d $cfg/one-reaction.ini $cfg/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI chem_rel=1e-2 chem_abs=1e-8 out=$PWD/$n "$@" > $n.log 2>&1 < /dev/null; }
o(){ n=$1 cpu=$2 np=$3 B=../$4 cfg=../$4/solvers/counterflow2d/config; shift 4; nice -n 19 taskset -c $cpu mpirun --bind-to none -np $np $B/build/counterflow2d $cfg/one-reaction.ini reactions=$H/reactions thermo=$H/thermo.compressibleGas out=$PWD/$n "$@" > $n.log 2>&1 < /dev/null; }
S="snapshots=0.02 0.1"
r s1 0 1 o031s "$S" & r q1 1 1 o031q "$S" & r s4 2-5 4 o031s "$S" nx=200 ny=80 & r q4 6-9 4 o031q "$S" nx=200 ny=80 & wait
r m8f 0-3 4 o029d nx=100 ny=40 & r s8f 4-7 4 o031s nx=100 ny=40 & wait
for p in "m1 s1" "m4 s4" "m8f s8f" "s1 q1" "s4 q4"; do set -- $p; bad=0; k=0; for f in $1/0.*/*; do k=$((k+1)); cmp -s $f $2/${f#*/} || bad=$((bad+1)); done; echo "$1 against $2: $bad of $k files differ"; [ $bad = 0 ] || python3 cmpc.py $1 $2 0.1 | grep "^0.1 \(OH\|T\|CO\) " | cut -c1-55; done
tail -qn 1 m4.log s4.log q4.log | cut -c1-200

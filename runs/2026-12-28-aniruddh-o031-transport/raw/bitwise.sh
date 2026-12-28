cd ~/bespoke-solvers/results/o030; . ./pre.sh; cd ..
for d in o031b; do (cd $d; nice -n 19 cmake -S solvers/counterflow2d -B build -DCMAKE_CXX_FLAGS=-Werror > cm.log 2>&1 < /dev/null; nice -n 19 taskset -c 0-7 cmake --build build -j8 < /dev/null 2>&1 | grep -E "warning|error|Error"; nice -n 19 taskset -c 0-7 ctest --test-dir build --output-on-failure < /dev/null 2>&1 | grep "tests passed\|FAIL"); done
mkdir -p stk; cd stk; C=../o029d/solvers/counterflow2d/config
r(){ n=$1 cpu=$2 np=$3 B=../$4 cfg=../$4/solvers/counterflow2d/config; shift 4; nice -n 19 taskset -c $cpu mpirun --bind-to none -np $np $B/build/counterflow2d $cfg/one-reaction.ini $cfg/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI chem_rel=1e-2 chem_abs=1e-8 out=$PWD/$n "$@" > $n.log 2>&1 < /dev/null; }
S="snapshots=0.02 0.1"
r m1 0 1 o029d "$S" & r c1 1 1 o031b "$S" & r m4 2-5 4 o029d "$S" nx=200 ny=80 & r c4 6-9 4 o031b "$S" nx=200 ny=80 & wait
for p in "m1 c1" "m4 c4"; do set -- $p; bad=0; k=0; for f in $1/0.*/*; do k=$((k+1)); cmp -s $f $2/${f#*/} || bad=$((bad+1)); done; echo "$1 against $2: $bad of $k files differ"; done; tail -n 2 m4.log c4.log | cut -c1-300

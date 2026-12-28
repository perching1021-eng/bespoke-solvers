cd ~/bespoke-solvers/results/o030; set +u; . ../deps/env-of.sh; export PRTE_MCA_hwloc_default_binding_policy=none PRTE_MCA_rmaps_default_mapping_policy=:oversubscribe
# two builds that differ in rounding only: with and without fused multiply-add
for v in a b; do f=; [ $v = b ] && f=-ffp-contract=off; nice -n 19 cmake -S solvers/counterflow2d -B build-$v "-DCMAKE_CXX_FLAGS=-Werror $f" > cm-$v.log 2>&1 < /dev/null; done
for v in a b; do nice -n 19 taskset -c 20-27 cmake --build build-$v -j4 --target counterflow2d < /dev/null 2>&1 | grep -E "warning|error" & done; wait
G=$WM_PROJECT_DIR/tutorials/combustion/reactingFoam/laminar/counterFlowFlame2D_GRI/constant; C=$PWD/solvers/counterflow2d/config
r(){ n=$1 v=$2 cpu=$3; shift 3; nice -n 19 taskset -c $cpu ./build-$v/counterflow2d $C/one-reaction.ini $C/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI out=$PWD/$n$v chem_rel=1e-2 chem_abs=1e-8 "$@" > $n$v.log 2>&1 < /dev/null; }
for v in a b; do c=20; [ $v = b ] && c=24; r off $v $c & r d3 $v $((c+1)) keep_drift=0.3 & r d1 $v $((c+2)) keep_drift=0.1 & r d03 $v $((c+3)) keep_drift=0.03 & done; wait

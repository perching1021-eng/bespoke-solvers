#!/usr/bin/env bash
# O-031: main and the three stacked changes at the final GRI tolerances (1e-2, 1e-8). Exclusive slot; the builds are part of the job.
cd ~/bespoke-solvers/results; set +u; . deps/env-of.sh; export PRTE_MCA_hwloc_default_binding_policy=none PRTE_MCA_rmaps_default_mapping_policy=:oversubscribe
for d in o029d o031b2 o031s o031q; do (cd $d; rm -rf build; cmake -S solvers/counterflow2d -B build -DCMAKE_BUILD_TYPE=Release > cmake.log 2>&1 < /dev/null; make -C build -j8 counterflow2d < /dev/null > make.log 2>&1); done; sleep 60; mkdir -p o031u; rm -f o031u/*
G=$WM_PROJECT_DIR/tutorials/combustion/reactingFoam/laminar/counterFlowFlame2D_GRI/constant
r(){ n=$1 d=$2 np=$3 cpu=$4; shift 4; sleep 15; C=$d/solvers/counterflow2d/config; taskset -c $cpu mpirun --bind-to none -np $np $d/build/counterflow2d $C/one-reaction.ini $C/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI out=none chem_rel=1e-2 chem_abs=1e-8 "$@" < /dev/null > o031u/$n.log 2>&1; }
for k in 1 2 3; do for c in "a 1 0 nx=100 ny=40" "b 4 0,2,4,6 nx=200 ny=80"; do set -- $c; s=$1 np=$2 cpu=$3; shift 3
r $s$k-main o029d $np $cpu "$@"; r $s$k-cache o031b2 $np $cpu "$@"; r $s$k-select o031s $np $cpu "$@"; r $s$k-props o031q $np $cpu "$@"; done; done

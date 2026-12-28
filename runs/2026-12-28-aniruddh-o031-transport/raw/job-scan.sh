#!/usr/bin/env bash
# O-031: transport stages for a few species at a time, exclusive slot. GRI from the start to 0.002 s with chemistry kept cheap; only the "scalars" time is read.
cd ~/bespoke-solvers/results/o031; set +u; . ../deps/env-of.sh; rm -rf t; mkdir t; export PRTE_MCA_hwloc_default_binding_policy=none PRTE_MCA_rmaps_default_mapping_policy=:oversubscribe
G=$WM_PROJECT_DIR/tutorials/combustion/reactingFoam/laminar/counterFlowFlame2D_GRI/constant; C=$PWD/solvers/counterflow2d/config
r(){ n=$1 np=$2 cpu=$3; shift 3; sleep 3; taskset -c $cpu mpirun --bind-to none -np $np ./build/counterflow2d $C/one-reaction.ini $C/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI out=none chem_rel=1e-1 chem_abs=1e-6 snapshots=0.002 "$@" < /dev/null > t/$n.log 2>&1; }
for k in 1 2 3; do for b in 0 1 2 4 8 16; do r a$b-$k 1 0 nx=100 ny=40 scalar_block=$b; r c$b-$k 4 0,2,4,6 nx=200 ny=80 scalar_block=$b; done; done
for b in 0 1 2 4 8 16; do r b$b-1 1 0 nx=200 ny=80 scalar_block=$b; r d$b-1 4 0,2,4,6 nx=400 ny=160 scalar_block=$b snapshots=0.0005; done

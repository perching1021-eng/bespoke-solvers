#!/usr/bin/env bash
# O-024: kernel (commit a4eb9db9) and OpenFOAM's seulex on GRI states at 5 times, dt 3e-4 s; ignition states come from a short stock GRI run
COMMIT=a4eb9db9
cd ~/bespoke-solvers/results/o024 || exit 1; set +u; . ../deps/env-of.sh; export FOAM_USER_APPBIN=$PWD/bin; mkdir -p bin st; rm -f st/*
T=$WM_PROJECT_DIR/tutorials/combustion; R="$T/reactingFoam/laminar/counterFlowFlame2D_GRI/constant/reactionsGRI $T/reactingFoam/laminar/counterFlowFlame2D_GRI/constant/thermo.compressibleGasGRI"
(wmake $COMMIT/cases/counterflow2d/openfoam/chemStates > wmake.log 2>&1 || tail -5 wmake.log) &
for w in 4 1; do (cmake -S $COMMIT/solvers/counterflow2d -B b$w -DCF2D_LANES=$w && make -C b$w) > make$w.log 2>&1 & done
rm -rf early; cp -r $T/reactingFoam/laminar/counterFlowFlame2D_GRI early
( cd early; foamDictionary system/controlDict -entry endTime -set 0.02 >/dev/null; foamDictionary system/controlDict -entry writeInterval -set 0.01 >/dev/null; blockMesh > log.bm; taskset -c 0 reactingFoam > log.rf 2>&1 )
wait; (cd b4 && ctest | tail -3 | head -1)
rm -rf late; cp -r $T/reactingFoam/laminar/counterFlowFlame2D_GRI late; (cd late; blockMesh > log.bm; for t in 0.05 0.2 0.5; do cp -r ../../o021/runs/tdac-prof/$t .; done)
i=2; for ct in early/0.01 early/0.02 late/0.05 late/0.2 late/0.5; do t=$(basename $ct); (taskset -c $i bin/chemStates -case $(dirname $ct) -time $t -dt 3e-4 -out $PWD/st/$t.txt | grep us/cell > st/of-$t.log) & i=$((i+2)); done; wait
for t in 0.01 0.02 0.05 0.2 0.5; do echo "## t=$t  OpenFOAM: $(cat st/of-$t.log)"; done
i=2; for t in 0.01 0.02 0.05 0.2 0.5; do (taskset -c $i b4/chem_check $R states st/$t.txt 3e-4 8 1e-1 3e-2 1e-2 1e-3 > st/w4-$t.log) & i=$((i+2)); done; wait
for t in 0.01 0.02 0.05 0.2 0.5; do echo "## t=$t"; tail -n +2 st/w4-$t.log; done

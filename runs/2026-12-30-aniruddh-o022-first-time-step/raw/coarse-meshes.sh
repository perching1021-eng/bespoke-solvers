# deltaT of OpenFOAM's first step: 1e-6 s is the same in every reference pair, so u does not see it (apratim, 30 Dec). Repeats of existing runs with only deltaT changed. No reference, no score: a test.
cd ~/bespoke-solvers/results/o030; . ./pre.sh; export HWLOC_COMPONENTS=-cuda,-nvml,-opencl; mkdir -p ../firststep; cd ../firststep; K=../holdout/openfoam; A=$PWD/../o022
[ -d ../holdout/openfoam ] || exit 2
one(){ n=$1 m=$2 dt=$3; APP=$A/app4o/reactingFoamBal TIGHT=1 nice -n 19 taskset -c 39 bash $K/run_level.sh counterFlowFlame2D $n $m system/controlDict:endTime=0.1 system/fvSolution:PIMPLE/momentumPredictor=yes system/controlDict:maxCo=0.05 system/controlDict:deltaT=$dt > $n.log 2>&1; echo "$n rc $? $(date -u +%H:%MZ) first $(grep '^Time =' $n/log.reactingFoam | head -3 | awk '{printf "%s ",$3}') steps $(grep -c '^Time =' $n/log.reactingFoam)"; }
one m100-1e-7 "100 40" 1e-7; one m100-1e-8 "100 40" 1e-8; one m200-1e-7 "200 80" 1e-7

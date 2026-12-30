# first3.sh : what OpenFOAM's first time step does to the reference (orch, 30 Dec 19:34 UTC; apratim's A-081). Repeats of reference runs with only deltaT changed. Waits for fs1 and one3; CPUs 18,19 (+38,39).
# 0.1 m/s: partner o022/runs/from-m4/T3-mp-co005 and T3-cont-co005 (400x160), P2-mp-co005 (200x80). 0.2 m/s: partner holdout/ref/one400-mp-co005 and one400-cont-co005.
cd ~/bespoke-solvers/results/o030; . ./pre.sh; export HWLOC_COMPONENTS=-cuda,-nvml,-opencl; cd ../firststep || exit 2; K=../holdout/openfoam A=$PWD/../o022 w=18,19,38,39
while [ ! -f ../det/one3.rc ] || [ ! -f ../det/fs1.rc ]; do sleep 20; done
r(){ n=$1; shift; awk "BEGIN{exit !($(df --output=avail -B1 . | tail -1)/2^30-0.4>=5)}" || { echo "$n: disk low, not started"; exit 3; }; s=$(date +%s); APP=$A/app4o/reactingFoamBal NP=4 SPLIT="(1 4 1)" nice -n 19 taskset -c $w "$@" > $n.log 2>&1; e=$?; echo "$n rc $e, $(( ($(date +%s)-s)/60 )) min, $(date -u +%d.%m.%H:%MZ), first $(grep '^Time =' $n/log.reactingFoam | head -3 | awk '{printf "%s ",$3}'), steps $(grep -c '^Time =' $n/log.reactingFoam)"; [ $e = 0 ] || exit $e; }
P=(system/fvSolution:solvers/p/solver=GAMG system/fvSolution:solvers/p/smoother=DICGaussSeidel system/fvSolution:PIMPLE/momentumPredictor=yes system/controlDict:endTime=0.1 system/controlDict:maxCo=0.05)
H=("0/U:boundaryField/fuel/value=uniform (0.2 0 0)" "0/U:boundaryField/air/value=uniform (-0.2 0 0)" system/controlDict:writeInterval=0.05)
B(){ echo "type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name outlet; surfaceFormat none; writeFields no; log no; writeControl timeStep; writeInterval 5; fields (phi); operation $1;"; }   # flux through the outlets, net and absolute: inflow = (abs - net) / 2. For apratim's O-034; changes no step
new(){ TIGHT=1 r $1 bash $K/run_level.sh counterFlowFlame2D $1 400 160 "${P[@]}" "${@:3}" system/controlDict:deltaT=$2 "system/controlDict:functions={ outNet { $(B sum) } outAbs { $(B sumMag) } }"; }
con(){ r $2 bash $K/continue_level.sh $1 $2 0.2 system/controlDict:maxCo=0.05; }
new m400-1e-7 1e-7; con m400-1e-7 m400c-1e-7
con $A/runs/P2-mp-co005 m200c-1e-6; con m200-1e-7 m200c-1e-7
new h400-1e-7 1e-7 "${H[@]}"; con h400-1e-7 h400c-1e-7
new m400-1e-8 1e-8; new m400-1e-6 1e-6
echo "queue finished"

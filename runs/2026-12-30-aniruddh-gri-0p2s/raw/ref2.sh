# second GRI run on 400x160 (maxCo 0.1 from the start), 0.1 to 0.2 s, for the step part of u; the same as lab-2 job 661. CPUs 30-37 (siblings of the reference's cores), nice 19.
cd ~/bespoke-solvers/results/o022; . ../o030/pre.sh 2>/dev/null || { cd ../o030; . ./pre.sh; cd ../o022; }
export HWLOC_COMPONENTS=-cuda,-nvml,-opencl SPLIT='(1 8 1)'; D=runs/G4-lin-co01-cont2
[ $(df --output=avail -BG . | tail -1 | tr -dc 0-9) -ge 12 ] || { echo "disk low"; exit 3; }
echo "$(date -u +%FT%H:%MZ) start"; (NP=8 APP=$PWD/app4g/reactingFoamBal nice -n 19 taskset -c 30-37 bash kit9/openfoam/continue_level.sh ../o023sp/G4-lin-co01 $D 0.2 system/controlDict:maxCo=0.1; echo "$(date -u +%FT%H:%MZ) ended $?") &
w=$!; sleep 60; c=30; for r in $(for p in $(pgrep -u $(id -u) reactingFoamBal); do [ "$(readlink /proc/$p/cwd)" = "$(readlink -f $D)" ] && echo $p; done); do taskset -pc $c $r; c=$((c+1)); done; tail -3 $D/log.reactingFoam; wait $w

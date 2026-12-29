# pauses my reference run on the same package, runs the series at normal priority, lets the reference go on whatever happens
cd ~/bespoke-solvers/results/o030; . ./pre.sh; cd ../ser6; export HWLOC_COMPONENTS=-cuda,-nvml,-opencl
A=$(echo $(pgrep -u $(id -u) reactingFoamBal)); echo "$(date -u +%H:%M) reference ranks: $(echo $A | wc -w)"
trap 'kill -CONT $A; echo "$(date -u +%H:%M) reference goes on"' EXIT
kill -STOP $A; sleep 60; python3 drive.py out1; echo "rc $?"

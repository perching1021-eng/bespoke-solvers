# 400x160 to 0.1 s: which part of the 1.8e-3 (CO, 0.1 s) is the shortcuts, which the step sequence
cd ~/bespoke-solvers/results/o030; . ./pre.sh
r(){ n=$1 v=$2 cpu=$3; shift 3; C=$PWD/../$v/solvers/counterflow2d/config; nice -n 19 taskset -c $cpu mpirun --bind-to none -np 4 $PWD/../$v/build/counterflow2d $C/one-reaction.ini $C/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI out=$PWD/$n nx=400 ny=160 "$@" > $n.log 2>&1 < /dev/null; echo "$n rc $? $(date -u +%H:%M) steps $(grep -c . $n.log)"; }
off="chem_stages=4 keep_lu=0 keep_quiet=1"
r off400 v-quiet 8,9,28,29 $off "snapshots=0.02 0.05 0.1" & r off400s v-quiet 20-23 $off "snapshots=0.005 0.01 0.02 0.05 0.1" & r all400s v-all 24-27 keep_quiet=16 "snapshots=0.005 0.01 0.02 0.05 0.1" & wait
sed 's/("0.1","0.2","0.3","0.5")/("0.02","0.05","0.1")/' cmpt.py > cmpt1.py
python3 cmpt1.py off400:all01-400-r4 off400s:all400s off400s:off400 all400s:all01-400-r4 ../o023sp/ours400:off400s ../o023sp/ours400:off400
for f in off400 off400s all400s all01-400-r4 ../o023sp/ours400; do grep -h " t 0.1 " $f.log | cut -c1-110; done

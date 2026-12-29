# how much two extra snapshots in the first 10 ms (other time steps, same settings) change our own answer, on 100x40 and 200x80
cd ~/bespoke-solvers/results/o030; . ./pre.sh
r(){ n=$1 np=$2 cpu=$3; shift 3; C=$PWD/../v-all/solvers/counterflow2d/config; nice -n 19 taskset -c $cpu mpirun --bind-to none -np $np $PWD/../v-all/build/counterflow2d $C/one-reaction.ini $C/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI out=$PWD/$n keep_quiet=16 "$@" > $n.log 2>&1 < /dev/null; echo "$n rc $?"; }
T="snapshots=0.005 0.01 0.02 0.05 0.1 0.2 0.3 0.5"; U="snapshots=0.007 0.02 0.05 0.1 0.2 0.3 0.5"
r snp200 1 8 nx=200 ny=80 "$T" & r snp200b 1 9 nx=200 ny=80 "$U" & (r snp100 1 28 "$T"; r snp100b 1 28 "$U") & wait
sed 's/("0.1","0.2","0.3","0.5")/("0.02","0.05","0.1","0.2","0.3","0.5")/' cmpt.py > cmpt6.py
python3 cmpt6.py all01-100:snp100 all01-100:snp100b all01-200:snp200 all01-200:snp200b

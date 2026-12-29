cd ~/bespoke-solvers/results/a079; . ../o030/pre.sh 2>/dev/null || { cd ../o030; . ./pre.sh; cd ../a079; }
S=$PWD/solvers/counterflow2d; D=$S/tests/data/one-reaction
r(){ n=$1 np=$2 cpu=$3; shift 3; nice -n 19 taskset -c $cpu mpirun --bind-to none -np $np build/counterflow2d $S/config/one-reaction.ini reactions=$D/reactions thermo=$D/thermo elements=1 out=$PWD/$n nx=200 ny=80 "$@" > $n.log 2>&1 < /dev/null; }
r ob200 2 30,31 & r ox200 2 32,33 pressure_abs=1e-3 & r oy200 2 34,35 pressure_abs=1e-2 & r oz200 2 36,37 pressure_tol=1e-4 & wait
python3 -I cmp.py ob200:ox200 ob200:oy200 ob200:oz200
for n in ob200 ox200 oy200 oz200; do echo "$n $(grep '^END' $n.log | grep -oE 'iterations.*') | $(grep '^LARGEST' $n.log | grep -oE 'N [^;]*')"; done

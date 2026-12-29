cd ~/bespoke-solvers/results/o030; . ./pre.sh
r(){ n=$1 cpu=$2 v=$3; shift 3; C=$PWD/../$v/solvers/counterflow2d/config; nice -n 19 taskset -c $cpu mpirun --bind-to none -np 1 $PWD/../$v/build/counterflow2d $C/one-reaction.ini $C/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI out=$PWD/$n elements=1 "$@" > $n.log 2>&1 < /dev/null; }
L="nx=200 ny=80"
(r qa100 8 v-quiet quiet=0.1 keep_quiet=4; r qb100 8 v-quiet quiet=0.1 keep_quiet=16) & (r qc100 9 v-quiet quiet=1 keep_quiet=4; r qd100 9 v-quiet quiet=1 keep_quiet=16) & r qb200 28 v-quiet $L quiet=0.1 keep_quiet=16 & r qd200 29 v-quiet $L quiet=1 keep_quiet=16 & wait
python3 cmpt.py tight100:qa100 tight100:qb100 tight100:qc100 tight100:qd100 tight200:qb200 tight200:qd200
for f in kp3-100 qa100 qb100 qc100 qd100 kp3-200 qb200 qd200; do echo "$f $(grep -oE 'cells integrated [0-9.]* %; steps per integrated cell [0-9.]*, rejected [0-9.]*' $f.log) $(grep -oE 'kept matrix [0-9.]* %' $f.log) $(grep -h '^LARGEST' $f.log | grep -oE '(C|N) -?[0-9.e-]+ ' | tr '\n' ' ')"; done

cd ~/bespoke-solvers/results/o030; . ./pre.sh; mkdir -p ../ign/half; cd ../ign/half; B=$PWD/../../v-quiet/build/counterflow2d; C=$PWD/../../v-quiet/solvers/counterflow2d/config
M="CH4 0.0552 O2 0.2201 N2 0.7247"
r(){ n=$1 cpu=$2 T=$3 end=$4; shift 4; nice -n 19 taskset -c $cpu mpirun --bind-to none -np 1 $B $C/one-reaction.ini $C/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI \
 nx=20 ny=10 "fuel=$M" "air=$M" "outlet=$M" fuel_velocity=0.01 air_velocity=0.01 fuel_temperature=$T air_temperature=$T outlet_temperature=$T t_start=$T dt_max=1.4e-4 snapshots=$end report_every=1 "$@" > $n.log 2>&1 < /dev/null
 echo "$n end $end $(grep -oE 'cells integrated [0-9.]* %' $n.log) $(grep '^END' $n.log | grep -oE 'steps [0-9]*') $(grep -E '^[0-9]+ t' $n.log | tail -1 | cut -c1-60)"; }
s(){ cpu=$1 T=$2; shift 2; for e in $*; do r i$T-k1-$e $cpu $T $e keep_quiet=1; r i$T-q-$e $cpu $T $e keep_quiet=16; done; }
s 8 1400 0.0017 0.0031 & s 9 1200 0.023 0.0415 & s 28 1100 0.12 0.2155 & wait

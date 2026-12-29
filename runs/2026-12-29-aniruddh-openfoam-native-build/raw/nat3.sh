cd ~/bespoke-solvers/results/ofnat; . ../o030/pre.sh 2>/dev/null || { cd ../o030; . ./pre.sh; cd ../ofnat; }; export HWLOC_COMPONENTS=-cuda,-nvml,-opencl
N=$WM_PROJECT_DIR/platforms/linux64GccDPInt32OptNative
g(){ k=$1 b=$2 cpu=$3; shift 3; [ $b = native ] && export LD_LIBRARY_PATH=$(echo $LD_LIBRARY_PATH | sed 's/linux64GccDPInt32Opt\b/linux64GccDPInt32OptNative/g') PATH=$N/bin:$PATH FOAM_LIBBIN=$N/lib && A=$N/bin/reactingFoam || A=$(command -v reactingFoam)
 APP=$A taskset -c $cpu nice -n 19 bash ../holdout/openfoam/run_level.sh counterFlowFlame2D_GRI $k 100 40 system/controlDict:endTime=0.004 system/controlDict:writeInterval=0.004 "$@" > $k.log 2>&1; echo "$k rc $? steps $(grep -c '^Time' $k/log.reactingFoam)"; }
rm -rf gpert gtshipped gtnative gtpert
P="0/U:boundaryField/fuel/value=uniform (0.10000000001 0 0)"
(g gpert shipped 18 "$P") & (g gtshipped2 shipped 19) & wait   # the same run twice as well: is it repeatable at all
(TIGHT=1 g gtshipped shipped 18) & (TIGHT=1 g gtnative native 19) & (TIGHT=1 g gtpert shipped 38 "$P") & wait
c(){ paste <(sed -n 23,4022p $1/0.004/T) <(sed -n 23,4022p $2/0.004/T) | awk -v n="$3" '{d=$1-$2; if(d<0)d=-d; s+=d*d; if(d>m)m=d} END{printf "%-62s rms %.2g K, largest %.2g K\n",n,sqrt(s/NR),m}'; }
c gshipped gtshipped2 "tutorial: shipped twice"; c gshipped gpert "tutorial: shipped, fuel inlet + 1e-10 relative"; c gshipped gnative "tutorial: shipped against native"
c gtshipped gtpert "tight linear solvers: shipped, fuel inlet + 1e-10"; c gtshipped gtnative "tight linear solvers: shipped against native"

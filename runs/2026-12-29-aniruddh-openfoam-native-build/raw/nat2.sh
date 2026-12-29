cd ~/bespoke-solvers/results/ofnat; . ../o030/pre.sh 2>/dev/null || { cd ../o030; . ./pre.sh; cd ../ofnat; }; export HWLOC_COMPONENTS=-cuda,-nvml,-opencl
N=$WM_PROJECT_DIR/platforms/linux64GccDPInt32OptNative
g(){ k=$1 b=$2 cpu=$3; [ $b = native ] && export LD_LIBRARY_PATH=$(echo $LD_LIBRARY_PATH | sed 's/linux64GccDPInt32Opt\b/linux64GccDPInt32OptNative/g') PATH=$N/bin:$PATH FOAM_LIBBIN=$N/lib && A=$N/bin/reactingFoam || A=$(command -v reactingFoam)
 APP=$A taskset -c $cpu nice -n 19 bash ../holdout/openfoam/run_level.sh $4 $k 100 40 system/controlDict:endTime=0.004 system/controlDict:writeInterval=0.004 > $k.log 2>&1; echo "$k rc $? steps $(grep -c '^Time' $k/log.reactingFoam) $(grep '^Exec ' $k/log.reactingFoam | grep -o 'Opt[A-Za-z]*')"; }
(g gshipped shipped 18 counterFlowFlame2D_GRI) & (g gnative native 19 counterFlowFlame2D_GRI) & wait
paste <(sed -n 23,4022p gshipped/0.004/T) <(sed -n 23,4022p gnative/0.004/T) | awk '{d=$1-$2; if(d<0)d=-d; s+=d*d; if(d>m)m=d} END{print "plain GRI, native against shipped: rms",sqrt(s/NR),"K, largest",m,"K"}'

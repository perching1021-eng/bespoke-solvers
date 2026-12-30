# hold1.sh : OpenFOAM's runs of the hold-out (ADR-0010, both inlets 0.2 m/s), after hold0.sh has chosen maxCo. Give the choice as CO=0.1 (or what came out). Q=gria, grib, one, one2 or gri2 (what the GRI hold-out needs on 200x80).
# gria, grib, gri2: the plan of ADR-0010 section 8 (orch, 30 Dec 14:54 UTC). X=0.1 or 0.05 is the step after 0.1 s. CO is only for the one-reaction queues now.
# one : CPUs 18,19 (+38,39): the TDAC and one-reaction tutorials (the bars), then the recipe of 0.1 m/s (record o022-reference-one-reaction-400x160), the runs with maxCo 0.05 or less (CO=0.05 is enough for these). No maxCo above CO.
# one3: what replaced one2.
# one2: its two runs with maxCo 0.1, after step 0 has allowed that.
# Rehearsal: DRY=1 (0.1 m/s, 100x40 and 40x16, a hundredth of the times). Snapshots every 50 ms, with GRI every 100 ms (disk); nothing is overwritten.
cd ~/bespoke-solvers/results/holdout || exit 2; . ../o030/pre.sh 2>/dev/null || { cd ../o030; . ./pre.sh; cd ../holdout; }
: "${CO:=0.05}" "${Q:?}"; export HWLOC_COMPONENTS=-cuda,-nvml,-opencl TIGHT=1; K=openfoam A=$PWD/../o022
V=0.2 F="400 160" M="200 80" B="100 40" D=${TAG:-ref} z=1; [ "$DRY" ] && V=0.1 F="100 40" M="40 16" B="20 8" D=${TAG:-reh} z=0.01
t(){ awk "BEGIN{printf \"%.10g\", $1*$z}"; }; h(){ awk "BEGIN{printf \"%.10g\", $1*$CO}"; }; cap(){ awk "BEGIN{print ($1<$CO)?$1:$CO}"; }
W=0.05; [ "$(cut -c1-3 <<< $Q)" = gri ] && W=0.1      # GRI: only the gated times, for the disk
U=("0/U:boundaryField/fuel/value=uniform ($V 0 0)" "0/U:boundaryField/air/value=uniform (-$V 0 0)" system/controlDict:writeInterval=$(t $W)); MP=system/fvSolution:PIMPLE/momentumPredictor=yes c=system/controlDict:maxCo
LIN='system/fvSchemes:divSchemes/div(phi,Yi_h)=Gauss multivariateIndependent { ".*" linear; }'; GA=(system/fvSolution:solvers/p/solver=GAMG system/fvSolution:solvers/p/smoother=DICGaussSeidel)
[ "$(cut -c1-3 <<< $Q)" = gri ] && [ -z "$DRY" ] && [ ! -d start20/co0.025/0.02 ] && { echo "step 0 is not at 20 ms"; exit 4; }
room(){ awk "BEGIN{f=$(df --output=avail -B1 . | tail -1)/2^30; printf \"%.2f GiB free, this run needs %.2f\\n\", f, $1; exit !(f-$1>=5)}"; }   # what the run writes must fit above 5 GiB (Aniruddh, 30 Dec 15:12 UTC)
r(){ n=$1; shift; room ${NEED:-0.3} || { echo "$n: disk low, not started"; exit 3; }; s=$(date +%s); "$@" > $D-$n.log 2>&1; e=$?; echo "$n rc $e, $(( ($(date +%s)-s)/60 )) min, $(date -u +%d.%m.%H:%MZ), steps $(grep -c '^Time =' $D/$n/log.reactingFoam)"; [ $e -eq 0 ] && tail -c 3000 $D/$n/log.reactingFoam | grep -q '^End' || { echo "$n did not end well, queue stopped"; exit 5; }; }
run(){ n=$1 app=$2 v=$3 mesh=$4 np=$5 cpu=$6; shift 6; APP=$app NP=$np SPLIT="(1 $np 1)" r $n nice -n 19 taskset -c $cpu bash $K/run_level.sh $v $D/$n $mesh "${U[@]}" "$@"; }
con(){ n=$1 app=$2 src=$3 end=$4 np=$5 cpu=$6; shift 6; APP=$app NP=$np SPLIT="(1 $np 1)" r $n nice -n 19 taskset -c $cpu bash $K/continue_level.sh $D/$src $D/$n $end "$@"; }
G4=$A/app4g/reactingFoamBal O4=$A/app4o/reactingFoamBal O2=$A/app2/reactingFoamBal gv=counterFlowFlame2D_GRI ov=counterFlowFlame2D E=system/controlDict:endTime D7=system/controlDict:deltaT=1e-7   # D7: the first step of every GRI run of the hold-out (orch, 30 Dec 20:36 UTC)
case $Q in
gria) c8=30-37 n8=8; [ "$DRY" ] && c8=18,38 n8=2   # the reference: 0.025 to 20 ms, 0.05 to 0.1 s, then X. OpenFOAM counts the write interval from the restart, so 0.02 + 0.08, then 0.1 + 0.1
 : "${X:?0.1 if the stability test passed, else 0.05}"
 run gri400-a0 $G4 $gv "$F" $n8 $c8 $E=$(t 0.02) $c=0.025 $MP $D7 "$LIN" system/controlDict:writeInterval=$(t 0.02)
 con gri400-a1 $G4 gri400-a0 $(t 0.1) $n8 $c8 $c=0.05 system/controlDict:writeInterval=$(t 0.08)
 NEED=0.4; con gri400-a $G4 gri400-a1 $(t 0.3) $n8 $c8 $c=$X system/controlDict:writeInterval=$(t 0.1);;
grib) c8=10-17 n8=8; [ "$DRY" ] && c8=19,39 n8=2    # the second run, once the main reference has left these CPUs
 run gri400-b $G4 $gv "$F" $n8 $c8 $E=$(t 0.1) $c=0.05 $MP $D7 "$LIN";;
one) w=18,19,38,39
 (unset TIGHT; run of-tdac100 reactingFoam counterFlowFlame2D_GRI_TDAC "$B" 1 18 $E=$(t 0.5)) & (unset TIGHT; run of-one100 reactingFoam $ov "$B" 1 19 $E=$(t 0.5)) & wait
 run one200-mp-co00125 $O4 $ov "$M" 4 $w $E=$(t 0.1) $c=$(cap 0.0125) $MP
 run one400-mp-co005 $O4 $ov "$F" 4 $w $E=$(t 0.1) $c=$(cap 0.05) $MP "${GA[@]}"
 run one400-mp-co0025 $O4 $ov "$F" 4 $w $E=$(t 0.1) $c=$(cap 0.025) $MP "${GA[@]}"
 run one400-mp-co00125 $O4 $ov "$F" 4 $w $E=$(t 0.1) $c=$(cap 0.0125) $MP "${GA[@]}"
 con one400-cont-co005 $O4 one400-mp-co005 $(t 0.3) 4 $w $c=$(cap 0.05)
 run one200-co005 $O2 $ov "$M" 4 $w $E=$(t 0.5) $c=$(cap 0.05);;
one2) w=18,19,38,39; [ "$(awk "BEGIN{print ($CO>=0.1)}")" = 1 ] || { echo "maxCo 0.1 is not allowed by step 0"; exit 6; }
 con one400-cont-co01 $O4 one400-mp-co005 $(t 0.5) 4 $w $c=$(cap 0.1)
 run one200-co01 $O2 $ov "$M" 4 $w $E=$(t 0.5) $c=$(cap 0.1);;
one3) w=18,19,38,39               # instead of one2 (0.1 is out; orch, 30 Dec 14:54 UTC): the stability test of 0.1 after the start (enters no u), then the pairs 0.05 and 0.025
 con one400-test-co01 $O4 one400-mp-co005 $(t 0.3) 4 $w $c=0.1            # same state at 0.1 s as one400-cont-co005, its partner
 con one400-cont-co0025 $O4 one400-mp-co0025 $(t 0.3) 4 $w $c=0.025       # from its own start with 0.025, so the difference to 0.05 holds the start too
 con one400-cont-co005-b $O4 one400-cont-co005 $(t 0.5) 4 $w $c=0.05
 run one200-co0025 $O2 $ov "$M" 4 $w $E=$(t 0.5) $c=0.025;;
gri2) c8=10-17 n8=8; [ "$DRY" ] && c8=19,39 n8=2    # 200x80, after grib: the reference's steps (mesh part, change from 0.3 to 0.5 s), then the same start to 20 ms and half the steps from there on (step part)
 : "${X:?as in gria}"; H=$(awk "BEGIN{print $X/2}")
 run gri200-a0 $G4 $gv "$M" $n8 $c8 $E=$(t 0.02) $c=0.025 $MP $D7 "$LIN" system/controlDict:writeInterval=$(t 0.02)
 con gri200-a1 $G4 gri200-a0 $(t 0.1) $n8 $c8 $c=0.05 system/controlDict:writeInterval=$(t 0.08)
 con gri200-a $G4 gri200-a1 $(t 0.5) $n8 $c8 $c=$X system/controlDict:writeInterval=$(t 0.1)
 con gri200-h1 $G4 gri200-a0 $(t 0.1) $n8 $c8 $c=0.025 system/controlDict:writeInterval=$(t 0.08)
 con gri200-h $G4 gri200-h1 $(t 0.5) $n8 $c8 $c=$H system/controlDict:writeInterval=$(t 0.1);;
esac; echo "queue $Q finished"

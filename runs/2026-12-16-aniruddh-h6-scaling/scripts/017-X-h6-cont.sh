#!/usr/bin/env bash
#QUEUE after=013-X-h6-scaling
# A-068: continuation of job 013 (host6 scaling), addendum 4: the calls of 013's loop that recorded no data, nothing else.
# DECISION (orch, 17:24 UTC 15 Dec): before each call, wait without a time limit until the 1-minute load has stayed under
# START_LOAD_MAX 2.5 on every reading for 15 min (readings every 20 s). This changes only when a call starts, never which data count.
# Everything else is job 013's procedure: tree 3165bec3 in results/wt-h6, build, keys, NODE, steps, mesh, h6pin per call, sampler,
# pre-burn, prefix, h6check rules (addendum 3), at most 2 re-time rounds per size (the last stands), h6assemble.
# A call is skipped when its series already has record/record.json (job 013 ran it). A series folder without a record means a call
# that crashed, not one that was refused: stop. The folders are 013's (perf-<M>-m<MESH>-h6v9, -h6v9rt1, -h6v9rt2); nothing is
# deleted. 013's 'ofctl post' ran before the series' last data, so this job runs the post control again after its last call.
set -u
TREE=3165bec3
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env.sh; . results/deps/env-of.sh
M=aniruddh-lab-xeon4410t-1; MESH=60x50x48; V=h6v9; Q=$R/results/queue; H=$R/results/h6
O=$R/results/h6-scaling; O2=$R/results/h6-scaling/cont; W=$R/results/wt-h6; B=$R/results/build-perf-$M
mkdir -p $O2; exec > >(tee -a $O2/job.log) 2>&1
echo "== A-068 host6 scaling continuation (addendum 4) start $(date -u +%FT%TZ)"
[ "$(git -C $W rev-parse --short=8 HEAD)" = $TREE ] || { echo "wt-h6 is not at $TREE: stop"; exit 1; }
[ -z "$(git -C $W status --porcelain)" ] || { echo "wt-h6 not clean: stop"; exit 1; }
command -v pimpleFoam > /dev/null || { echo "no pimpleFoam: stop"; exit 1; }
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set momentum.reciprocal=true --set projection.reciprocal=true --set momentum.tendency_fp32=true --set momentum.fused_stage=true"
NODE="--set run.grid_alpha_s=5e-7 --set run.grid_beta_s_per_byte=4.7e-10"
export RUN_PREFIX="setarch x86_64 -R" PRE_BURN=60 SAMPLE=1 SAMPLE_CPU=29 COOL_C=0 START_LOAD_MAX=2.5 OF_TIMING_HYGIENE=1
OURS_STEPS="stock=9000 x4=2000 x16=400"; OF_STEPS="stock=1400 x4=230 x16=40"; NPS=1,2,4,8,16,18
echo "throttle counters at start: $(. $W/bench/thermal.sh; thermal_pkgs_throttle)" | tee $O2/machine.txt
# ---- the start gate (addendum 4)
quiet15() { local n=0 t0=$(date -u +%T)
  while [ $n -lt 45 ]; do
    if python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < $START_LOAD_MAX else 1)"; then n=$((n + 1)); else n=0; fi
    sleep 20
  done
  echo "   gate: load < $START_LOAD_MAX for 15 min (waiting since $t0), passed $(date -u +%T)"; }
# ---- one harness call (013's, with the gate in place of waitload; a refusal after the gate goes back to the gate)
harness() {
  local var=$1 sz=$2 nps=$3 only=${4:-} rc=3 try=0
  while [ $rc = 3 ]; do
    try=$((try + 1)); quiet15
    h6pin "$var-$sz-np${nps//,/_}${only:+-$only}-cont$try" $O2 || exit 1
    echo "-- harness $var $sz np $nps ${only:-both} cont try $try start $(date -u +%T) load $(cut -d' ' -f1 /proc/loadavg)"
    (cd $W && env ${only:+$only=1} NPS=$nps MESH=$MESH DIMS=auto VARIANT=$var BUILD=$B OURS_SET="$KEYS $NODE" OURS_STEPS="$OURS_STEPS" \
       OF_STEPS="$OF_STEPS" bash bench/perf_channel395.sh $M "$sz") >> $O2/harness-$var-$sz.txt 2>&1 < /dev/null
    rc=$?
  done
  echo "   rc=$rc end $(date -u +%T)"; grep -E "^[0-9]+x1 " $O2/harness-$var-$sz.txt | tail -n 12 | sed 's/^/   /'
}
# have DIR: 0 if the series has its record, 1 if there is no folder, stop if a folder has no record (a crash, not a refusal)
have() { [ -e "$1/record/record.json" ] && return 0; [ -e "$1" ] && { echo "$1 exists without a record (a crashed call): stop"; exit 1; }; return 1; }
# need VAR SZ NPS: run what is missing of the two codes' series, in one call when both are missing (as 013 did)
need() {
  local var=$1 sz=$2 nps=$3 o=1 f=1
  have $W/results/bench/perf-$M-m$MESH-$var/ours-$sz && o=0
  have $W/results/bench/perf-$M-m$MESH-$var/of-$sz && f=0
  if [ $o = 1 ] && [ $f = 1 ]; then harness $var $sz $nps
  elif [ $o = 1 ]; then harness $var $sz $nps OURS_ONLY
  elif [ $f = 1 ]; then harness $var $sz $nps OF_ONLY
  else echo "   $var $sz: both series recorded by job 013: skip"; fi
}
ofctl() { local t=$1; quiet15
  h6pin "ofctl-$t" $O2 || exit 1
  echo "-- pimpleFoam control $t $(date -u +%T) load $(cut -d' ' -f1 /proc/loadavg)"
  (cd $W && python3 bench/run_scaling.py --parser openfoam --warmup 5 --machine $M --slug h6-ofctl-$t --np 4 --threads 1 --repeats 3 \
    --outdir $O2/ofctl-$t --pre-repeat "PRE_BURN=$PRE_BURN BURN_BIN=$B/ch395 PIN='$PIN' bash bench/pre_burn.sh {np} 4" \
    --question "A-068 host6 pimpleFoam control ($t, continuation): x16 np 4, fair timing, same procedure as the series" \
    --cmd "OF_TIMING_HYGIENE=1 SIZE=x16 MPIRUN_FLAGS='$PIN' bash bench/sample_run.sh {out} -- $RUN_PREFIX cases/channel395/openfoam/run_baseline.sh {np} 40 perf-x16" \
    < /dev/null 2>&1 | tail -n 1); }
# ---- run (013's loop; no rm, no build: the build is 013's and the harness finds nothing to do)
D=$W/results/bench/perf-$M-m$MESH
taskset -pc 9,29 $$ > /dev/null
. $H/h6pin.sh
for sz in stock x4 x16; do
  need $V $sz $NPS
  python3 $H/h6check.py $D-$V/ours-$sz $D-$V/of-$sz --json $O2/check-$sz-main.json | tee $O2/check-$sz-main.txt
  for k in 1 2; do
    prev=$O2/check-$sz-$([ $k = 1 ] && echo main || echo rt$((k - 1))).json
    for code in ours of; do
      nps=$(python3 -c "import json; print(','.join(str(v['np']) for v in json.load(open('$prev')) if v['verdict'] == 'RETIME' and v['code'] == ('ours' if '$code' == 'ours' else 'openfoam')))")
      [ -n "$nps" ] || continue
      if have $D-${V}rt$k/$code-$sz; then echo "   ${V}rt$k $code $sz: recorded by job 013: skip"
      else harness ${V}rt$k $sz $nps $([ $code = ours ] && echo OURS_ONLY || echo OF_ONLY); fi
    done
    ls -d $D-${V}rt$k/ours-$sz $D-${V}rt$k/of-$sz 2> /dev/null | grep -q . || break
    python3 $H/h6check.py $(ls -d $D-${V}rt$k/ours-$sz $D-${V}rt$k/of-$sz 2> /dev/null) --json $O2/check-$sz-rt$k.json | tee $O2/check-$sz-rt$k.txt
  done
done
ofctl post
[ -d $O/final ] && mv $O/final $O/final-job013
python3 $H/h6assemble.py $O/final $D-$V $(ls -d $D-${V}rt1 $D-${V}rt2 2> /dev/null) | tee $O2/assemble.txt
SERIES=$(python3 -c "import json; print([q for q in json.load(open('$O/final/of-x16/record/record.json'))['points'] if q['np'] == 4][0]['median_time_per_step_s'])")
python3 - $O/ofctl-pre $O2/ofctl-post $SERIES > $O2/ofctl-verdict.txt <<'PY'
import json, statistics, sys
from pathlib import Path
s = float(sys.argv[3])
t = [r["time_per_step_s"] for d in sys.argv[1:3] for r in json.loads((Path(d) / "record" / "record.json").read_text())["points"][0]["runs"]]
m = statistics.median(t); d = m / s - 1
print(f"control runs {[round(x, 4) for x in t]} median {m:.5f} s/step vs this job's of-x16 np 4 {s:.5f}: {100*d:+.2f} % -> {'SERIES STAND' if abs(d) <= 0.03 else 'CONTROL FAILS'}")
PY
cat $O2/ofctl-verdict.txt
for d in $D-$V $D-${V}rt1 $D-${V}rt2; do [ -d $d ] && cp -r $d $O/; done
echo "throttle counters at end: $(. $W/bench/thermal.sh; thermal_pkgs_throttle)" | tee -a $O2/machine.txt
echo "== end $(date -u +%FT%TZ)"

#!/usr/bin/env bash
# A-068: host6 scaling across 2 packages, both codes, for scorecard-h6-v9keys-ofhyg.
# Pre-registration: results/h6/prereg-h6-scaling.md (08:16 UTC 15 Dec), addendum 1 (08:24 UTC), addendum 2 (sent 09:5x UTC: step
# counts, one harness call per size, placement by h6pin.sh, thresholds, no STOP / cool-down / co-tenant waits, the np 1-8 predictions
# from package 1's triad curve). HUMAN DECISION (Aniruddh, ~09:50 UTC, via orch 09:39): option (b), accept and filter per repeat.
# Tree: main at 3165bec3 (#205 merged; orch: "the A-068 job cites 3165bec3"), in results/wt-h6. Output: results/h6-scaling/ (O).
# Placement (h6pin.sh, decided again before every harness call and control, probe-checked): each rank on the first hardware thread
# of its core, np 1-8 on package 1's cores other than the service's current one, 16 = 8+8, 18 = 9+9; core 9 holds this job's own
# processes (taskset 9,29) and the sampler (29).
# Per size (stock, x4, x16): one harness call with np 1,2,4,8,16,18 for both codes (ours first). h6check.py then
# flags each point under the pre-registered rules. Flagged points are re-timed, that code's points only, in at most 2 rounds;
# the last re-time stands, clean or not. h6assemble.py builds the final records. A pimpleFoam control (x16 np 4, x3) runs
# before and after, and must fall within 3 % of the job's own of-x16 np 4 median.
set -u
TREE=3165bec3
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env.sh; . results/deps/env-of.sh
M=aniruddh-lab-xeon4410t-1; MESH=60x50x48; V=h6v9; Q=$R/results/queue; H=$R/results/h6
O=$R/results/h6-scaling; W=$R/results/wt-h6; B=$R/results/build-perf-$M
mkdir -p $O; exec > >(tee -a $O/job.log) 2>&1
echo "== A-068 host6 scaling start $(date -u +%FT%TZ)"
# ---- tree
git fetch -q -f results/h6.bundle refs/remotes/origin/main:refs/bundles/h6main 2>&1 | tail -n 1
[ -d $W ] || git worktree add -q --detach $W refs/bundles/h6main
git -C $W checkout -q -f --detach "$TREE" || { echo "cannot check out $TREE: stop"; exit 1; }
[ -z "$(git -C $W status --porcelain)" ] || { echo "wt-h6 not clean: stop"; exit 1; }
git -C $W log --oneline -1 | cut -c1-120 | tee $O/commit.txt
# ---- preconditions (OpenFOAM built; the service on package 1, checked by h6pin before every call; nothing else of ours running)
command -v pimpleFoam > /dev/null || { echo "no pimpleFoam: stop"; exit 1; }
[ "$(git -C $W rev-parse --short=8 HEAD)" = 3165bec3 ] || { echo "wt-h6 is not at 3165bec3: stop"; exit 1; }
# ---- fixed settings (prereg)
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set momentum.reciprocal=true --set projection.reciprocal=true --set momentum.tendency_fp32=true --set momentum.fused_stage=true"
NODE="--set run.grid_alpha_s=5e-7 --set run.grid_beta_s_per_byte=4.7e-10"
export RUN_PREFIX="setarch x86_64 -R" PRE_BURN=60 SAMPLE=1 SAMPLE_CPU=29 COOL_C=0 START_LOAD_MAX=2.5 OF_TIMING_HYGIENE=1
OURS_STEPS="stock=9000 x4=2000 x16=400"; OF_STEPS="stock=1400 x4=230 x16=40"; NPS=1,2,4,8,16,18
{ echo "THP $(cat /sys/kernel/mm/transparent_hugepage/enabled) defrag $(cat /sys/kernel/mm/transparent_hugepage/defrag)"
  echo "ASLR $(cat /proc/sys/kernel/randomize_va_space) governor $(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor) EPP $(cat /sys/devices/system/cpu/cpu0/cpufreq/energy_performance_preference 2>/dev/null)"
  echo "RUN_PREFIX $RUN_PREFIX PRE_BURN $PRE_BURN SAMPLE $SAMPLE SAMPLE_CPU $SAMPLE_CPU COOL_C $COOL_C START_LOAD_MAX $START_LOAD_MAX OF_TIMING_HYGIENE $OF_TIMING_HYGIENE"
  echo "OURS_STEPS $OURS_STEPS; OF_STEPS $OF_STEPS; NPS $NPS"; echo "KEYS $KEYS"; echo "NODE $NODE"
  echo "placement: h6pin.sh (copied to the output), decided again before every harness call and control; each decision in pin-<tag>.txt"
  echo "throttle counters (package order): $(. $W/bench/thermal.sh; thermal_pkgs_throttle)"; } > $O/machine.txt 2>&1
cat $O/machine.txt; bash $Q/numa-sysfs.sh > $O/numa.txt
# ---- waits
waitload() { local i; for i in $(seq 90); do python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < $START_LOAD_MAX else 1)" && return 0; sleep 20; done
  echo "load still >= $START_LOAD_MAX after 30 min ($(cut -d' ' -f1 /proc/loadavg))"; return 1; }
# ---- one harness call: harness VARIANT SIZES NPS [OURS_ONLY|OF_ONLY]
harness() {
  local var=$1 sz=$2 nps=$3 only=${4:-} rc=3 try
  for try in 1 2 3; do   # rc 3 = the harness refused to start (1-min load >= START_LOAD_MAX): wait and try again, at most 3 times
    waitload || true
    h6pin "$var-$sz-np${nps//,/_}${only:+-$only}-try$try" $O || exit 1
    echo "-- harness $var $sz np $nps ${only:-both} try $try start $(date -u +%T) load $(cut -d' ' -f1 /proc/loadavg)"
    (cd $W && env ${only:+$only=1} NPS=$nps MESH=$MESH DIMS=auto VARIANT=$var BUILD=$B OURS_SET="$KEYS $NODE" OURS_STEPS="$OURS_STEPS" \
       OF_STEPS="$OF_STEPS" bash bench/perf_channel395.sh $M "$sz") >> $O/harness-$var-$sz.txt 2>&1 < /dev/null
    rc=$?; [ $rc = 3 ] || break
  done
  echo "   rc=$rc end $(date -u +%T)"; grep -E "^[0-9]+x1 " $O/harness-$var-$sz.txt | tail -n 12 | sed 's/^/   /'
}
# ---- pimpleFoam control (the series' own procedure: pre-burn, prefix, sampler, PIN)
ofctl() { local t=$1; waitload || true
  h6pin "ofctl-$t" $O || exit 1
  echo "-- pimpleFoam control $t $(date -u +%T) load $(cut -d' ' -f1 /proc/loadavg)"
  (cd $W && python3 bench/run_scaling.py --parser openfoam --warmup 5 --machine $M --slug h6-ofctl-$t --np 4 --threads 1 --repeats 3 \
    --outdir $O/ofctl-$t --pre-repeat "PRE_BURN=$PRE_BURN BURN_BIN=$B/ch395 PIN='$PIN' bash bench/pre_burn.sh {np} 4" \
    --question "A-068 host6 pimpleFoam control ($t): x16 np 4, fair timing, same procedure as the series, against this job's series" \
    --cmd "OF_TIMING_HYGIENE=1 SIZE=x16 MPIRUN_FLAGS='$PIN' bash bench/sample_run.sh {out} -- $RUN_PREFIX cases/channel395/openfoam/run_baseline.sh {np} 40 perf-x16" \
    < /dev/null 2>&1 | tail -n 1); }
# ---- run
D=$W/results/bench/perf-$M-m$MESH
rm -rf $D-$V $D-${V}rt1 $D-${V}rt2
(cd $W && cmake -S solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release > $O/build.log 2>&1 && nice -n 10 taskset -c 0-8,20-28 cmake --build $B -j 8 >> $O/build.log 2>&1) || { echo "build failed: $O/build.log"; exit 1; }   # -j 8 first, so the harness build steps find nothing to do
taskset -pc 9,29 $$ > /dev/null   # from here on, every process of this job except the ranks runs on core 9 (the sampler on 29)
. $H/h6pin.sh
ofctl pre
for sz in stock x4 x16; do
  harness $V $sz $NPS
  python3 $H/h6check.py $D-$V/ours-$sz $D-$V/of-$sz --json $O/check-$sz-main.json | tee $O/check-$sz-main.txt
  for k in 1 2; do   # re-time rounds: the flagged points of each code, that code only; the last one stands
    prev=$O/check-$sz-$([ $k = 1 ] && echo main || echo rt$((k - 1))).json
    for code in ours of; do
      nps=$(python3 -c "import json; print(','.join(str(v['np']) for v in json.load(open('$prev')) if v['verdict'] == 'RETIME' and v['code'] == ('ours' if '$code' == 'ours' else 'openfoam')))")
      [ -n "$nps" ] && harness ${V}rt$k $sz $nps $([ $code = ours ] && echo OURS_ONLY || echo OF_ONLY)
    done
    ls -d $D-${V}rt$k/ours-$sz $D-${V}rt$k/of-$sz 2> /dev/null | grep -q . || break
    python3 $H/h6check.py $(ls -d $D-${V}rt$k/ours-$sz $D-${V}rt$k/of-$sz 2> /dev/null) --json $O/check-$sz-rt$k.json | tee $O/check-$sz-rt$k.txt
  done
done
ofctl post
python3 $H/h6assemble.py $O/final $D-$V $(ls -d $D-${V}rt1 $D-${V}rt2 2> /dev/null) | tee $O/assemble.txt
SERIES=$(python3 -c "import json; print([q for q in json.load(open('$O/final/of-x16/record/record.json'))['points'] if q['np'] == 4][0]['median_time_per_step_s'])")
python3 - $O $SERIES > $O/ofctl-verdict.txt <<'PY'
import json, statistics, sys
from pathlib import Path
O, s = Path(sys.argv[1]), float(sys.argv[2])
t = [r["time_per_step_s"] for k in ("pre", "post") for r in json.loads((O / f"ofctl-{k}" / "record" / "record.json").read_text())["points"][0]["runs"]]
m = statistics.median(t); d = m / s - 1
print(f"control runs {[round(x, 4) for x in t]} median {m:.5f} s/step vs this job's of-x16 np 4 {s:.5f}: {100*d:+.2f} % -> {'SERIES STAND' if abs(d) <= 0.03 else 'CONTROL FAILS'}")
PY
cat $O/ofctl-verdict.txt
cp -r $D-$V $O/; ls -d $D-${V}rt1 $D-${V}rt2 2> /dev/null | xargs -r -I{} cp -r {} $O/
cp $H/h6check.py $H/h6assemble.py $H/predict.py $H/h6pin.sh $O/ 2> /dev/null
echo "throttle counters at end: $(. $W/bench/thermal.sh; thermal_pkgs_throttle)" | tee -a $O/machine.txt
echo "== end $(date -u +%FT%TZ)"

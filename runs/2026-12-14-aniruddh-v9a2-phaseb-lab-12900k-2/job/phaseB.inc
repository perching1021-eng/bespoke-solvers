#!/usr/bin/env bash
# v9 attempt 2, PHASE B (DRAFT until Phase A's outcome and the Phase B prereg are sent): the final re-time of EVERY timing series of BOTH
# codes on this machine (stock / x4 / x16 at np 1, 2, 4; 5 repeats) with the fixes Phase A picked, identical for both codes (FIX), plus
# the pimpleFoam x16 np 4 control 3 + 3 (pre / post, the same FIX) against this job's own series value (within +-3 %), and the
# optional np 8 curve points (ours stock and x4; not on the card). Tree: wt-v9 (c87748cd, attempt 1's build) + the harness patch of #184
# (bench/ only; merged as d44f198c, cited in the record). Keys, node alpha/beta, OURS_STEPS and OF step counts as attempt 1.
# Needs: MACHINE, O, FIX ("K=V K=V"; '+' = a space in V). Output: $W/results/bench/perf-$MACHINE-m60x50x48-v9a2 (ours-*, of-*), copied to $O.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
mkdir -p $O
W=$R/results/wt-v9; B=$R/results/build-perf-v9; P=$R/results/queue/v9a2-harness-B.patch
[ "$(md5sum < $P | cut -c1-32)" = "${PATCH_MD5:?set PATCH_MD5}" ] || { echo "harness patch md5 mismatch: stop"; exit 1; }
git fetch -q -f results/v9.bundle aniruddh/v9-preview:refs/bundles/v9 2>&1 | tail -n 1
git -C $W checkout -q -f --detach refs/bundles/v9
rm -f $W/bench/cool_repeat.sh $W/bench/pre_burn.sh $W/bench/sample_run.sh $W/bench/nothp.py
[ "$(git -C $W rev-parse --short=8 HEAD)" = c87748cd ] || { echo "wt-v9 is not at c87748cd: stop"; exit 1; }
git -C $W apply $P || { echo "harness patch does not apply: stop"; exit 1; }
cp $P $O/; git -C $W log --oneline -1 | cut -c1-100 > $O/commit.txt; git -C $W status --short >> $O/commit.txt
[ -x $B/channel395 ] && [ -x $B/ch395 ] || { echo "no $B/channel395 or ch395: stop"; exit 1; }
{ echo "THP $(cat /sys/kernel/mm/transparent_hugepage/enabled) defrag $(cat /sys/kernel/mm/transparent_hugepage/defrag)"
  echo "ASLR $(cat /proc/sys/kernel/randomize_va_space) EPP $(cat /sys/devices/system/cpu/cpu0/cpufreq/energy_performance_preference)"
  echo "RAPL PL1 $(cat /sys/class/powercap/intel-rapl:0/constraint_0_power_limit_uw) uW window $(cat /sys/class/powercap/intel-rapl:0/constraint_0_time_window_us) us PL2 $(cat /sys/class/powercap/intel-rapl:0/constraint_1_power_limit_uw) uW"
  echo "FIX $FIX"; } > $O/machine.txt 2>&1
cat $O/machine.txt
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set momentum.reciprocal=true --set projection.reciprocal=true --set momentum.tendency_fp32=true --set momentum.fused_stage=true"
NODE="--set run.grid_alpha_s=5e-7 --set run.grid_beta_s_per_byte=4.7e-10"
waitidle() { for i in $(seq 60); do python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.0 else 1)" && return 0; sleep 30; done; return 1; }
export SAMPLE=1   # as in every Phase A arm (the procedure Phase A validated)
for tok in $FIX; do k=${tok%%=*} v=${tok#*=}; export "$k=${v//+/ }"; done
env | grep -E '^(COOL_EACH|PRE_BURN|RUN_PREFIX|LOAD_MAX|SAMPLE)=' | sort | tee -a $O/machine.txt
PIN="--bind-to core --map-by core"
# the control's per-repeat hook and prefix = the harness's for this FIX (the same procedure as the series)
PREH=(); [ "${PRE_BURN:-0}" != 0 ] && PREH=(--pre-repeat "PRE_BURN=$PRE_BURN BURN_BIN=$B/ch395 PIN='$PIN' bash bench/pre_burn.sh {np} 4")
[ "${COOL_EACH:-0}" = 1 ] && PREH=(--pre-repeat "COOL_C=50 COOL_WAIT=600 LOAD_MAX=1.0 LOAD_WAIT=600 bash bench/cool_repeat.sh 4")
ofctl() { local t=$1; echo "-- pimpleFoam control $t $(date -u +%T) load $(cut -d' ' -f1 /proc/loadavg)"
  (cd $W && python3 bench/run_scaling.py --parser openfoam --warmup 5 --machine $MACHINE --slug v9a2-ofctl-$t --np 4 --threads 1 --repeats 3 \
    --outdir $O/ofctl-$t "${PREH[@]}" --question "v9 attempt 2 pimpleFoam control ($t): x16 np 4, fair timing, FIX $FIX, against this job's series" \
    --cmd "OF_TIMING_HYGIENE=1 SIZE=x16 MPIRUN_FLAGS='$PIN' bash bench/sample_run.sh {out} -- ${RUN_PREFIX:-} cases/channel395/openfoam/run_baseline.sh {np} 25 perf-x16" < /dev/null 2>&1 | tail -n 1); }   # the series' wrap (SAMPLE=1 + prefix)
waitidle || { echo "machine not idle: stop"; exit 1; }
ofctl pre; waitidle
V=v9a2; D=$W/results/bench/perf-$MACHINE-m60x50x48-$V; rm -rf $D
echo "== series (both codes) start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
(cd $W && MESH=60x50x48 DIMS=auto VARIANT=$V BUILD=$B OURS_SET="$KEYS $NODE" OURS_STEPS="stock=4668 x4=540 x16=173" OF_TIMING_HYGIENE=1 \
  bash bench/perf_channel395.sh $MACHINE "stock x4 x16") > $O/series.txt 2>&1 < /dev/null
echo "series rc=$? end $(date -u +%T)"; grep -E "^-- |^[0-9]+x1 " $O/series.txt
waitidle; ofctl post
SERIES=$(python3 -c "import json; p=[q for q in json.load(open('$D/of-x16/record/record.json'))['points'] if q['np']==4][0]; print(p['median_time_per_step_s'])")
python3 - $O $SERIES > $O/ofctl-verdict.txt <<'PY'
import json, statistics, sys
from pathlib import Path
O, s = Path(sys.argv[1]), float(sys.argv[2])
t = [r["time_per_step_s"] for k in ("pre", "post") for r in json.loads((O / f"ofctl-{k}" / "record" / "record.json").read_text())["points"][0]["runs"]]
m = statistics.median(t); d = m / s - 1
print(f"control runs {[round(x, 4) for x in t]} median {m:.5f} s/step vs this job's series {s:.5f}: {100*d:+.2f} % -> {'SERIES STANDS' if abs(d) <= 0.03 else 'CONTROL FAILS'}")
PY
cat $O/ofctl-verdict.txt
cp -r $D $O/
if [ "${NP8:-1}" = 1 ]; then waitidle
  echo "== np 8 curve points (ours stock, x4; not on the card) start $(date -u +%FT%TZ)"
  (cd $W && NPS=8 MESH=60x50x48 DIMS=auto OURS_ONLY=1 VARIANT=${V}np8 BUILD=$B OURS_SET="$KEYS $NODE" OURS_STEPS="stock=4668 x4=540 x16=173" \
    bash bench/perf_channel395.sh $MACHINE "stock x4") > $O/np8.txt 2>&1 < /dev/null
  echo "np8 rc=$?"; grep -E "^[0-9]+x1 " $O/np8.txt; cp -r ${D}np8 $O/
fi
git -C $W checkout -q -f --detach refs/bundles/v9; rm -f $W/bench/cool_repeat.sh $W/bench/pre_burn.sh $W/bench/sample_run.sh $W/bench/nothp.py
echo "end $(date -u +%FT%TZ)"

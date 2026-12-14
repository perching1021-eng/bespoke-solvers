#!/usr/bin/env bash
# v9 attempt 2, PHASE A diagnostic (Aniruddh via orch 07:09 UTC 14 Dec; prereg results/v9a2/prereg-phaseA.md, sent to orch before this ran).
# NOT a card input. Tree: c87748cd (wt-v9, attempt 1's worktree and build: the build dir's cmake cache is tied to it) + the harness patch v9a2-harness.patch (#184's commits 03359aa5 and
# 1a9a545a on bench/: COOL_EACH, PRE_BURN, RUN_PREFIX, SAMPLE; bench/README.md left out). Build results/build-perf-v9 (attempt 1's),
# keys and node alpha/beta as attempt 1, OURS_STEPS as attempt 1. No FFTW wisdom exists with poisson.solver=mg (attempt 1's folders
# hold none); each arm's untimed 6-step pre-run is the harness's, as in attempt 1. Each arm: perf_channel395.sh OURS_ONLY=1 with NPS=$NP REPEATS=10 SAMPLE=1 and the arm's control, in its own VARIANT folder.
# Needs: MACHINE, O, SIZE, NP, ARMS ("name|K=V K=V" lines; '+' = a space in V).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
mkdir -p $O
W=$R/results/wt-v9; B=$R/results/build-perf-v9; P=$R/results/queue/v9a2-harness.patch
[ "$(md5sum < $P | cut -c1-32)" = 6930361d8e75f3a3cda00ac993b40037 ] || { echo "harness patch md5 mismatch: stop"; exit 1; }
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
  grep -E "MemFree|AnonHugePages" /proc/meminfo; } > $O/machine.txt 2>&1
cat $O/machine.txt
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set momentum.reciprocal=true --set projection.reciprocal=true --set momentum.tendency_fp32=true --set momentum.fused_stage=true"
NODE="--set run.grid_alpha_s=5e-7 --set run.grid_beta_s_per_byte=4.7e-10"
waitidle() { for i in $(seq 60); do python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.0 else 1)" && return 0; sleep 30; done; return 1; }
while IFS='|' read -r arm envs <&3; do   # fd 3: mpirun reads stdin, which ended the loop after one arm in jobs 500/501
  [ -n "$arm" ] || continue
  V=v9a2$arm; D=$W/results/bench/perf-$MACHINE-m60x50x48-$V
  rm -rf $D
  waitidle || { echo "machine not idle before $arm: stop"; exit 1; }
  echo "== arm $arm ($envs) start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
  (cd $W || exit 1
   for tok in $envs; do k=${tok%%=*} v=${tok#*=}; export "$k=${v//+/ }"; done   # '+' stands for a space inside a value
   env | grep -E '^(COOL_EACH|PRE_BURN|RUN_PREFIX)=' | sort
   MESH=60x50x48 DIMS=auto OURS_ONLY=1 VARIANT=$V BUILD=$B OURS_SET="$KEYS $NODE" OURS_STEPS="stock=4668 x4=540 x16=173" \
     NPS=$NP REPEATS=10 SAMPLE=1 bash bench/perf_channel395.sh $MACHINE $SIZE) > $O/$arm.txt 2>&1 < /dev/null
  echo "arm $arm rc=$? end $(date -u +%T)"; grep -E "^[0-9]+x1 " $O/$arm.txt | tail -n 1
  python3 - $D/ours-$SIZE <<'PY'
import json, sys
from pathlib import Path
d = Path(sys.argv[1]); r = json.load(open(d / "record" / "record.json")); p = r["points"][0]
t = [x["time_per_step_s"] * 1e3 for x in p["runs"]]
summ = [((d / "runs" / f"np{p['np']}-t1-r{i}" / "samples.txt").read_text().strip().splitlines() or ["?"])[-1] for i in range(len(t))]
for i, (x, s) in enumerate(zip(t, summ)): print(f"  r{i} {x:.4f} ms  {s}")
print(f"  median {p['median_time_per_step_s']*1e3:.4f} ms spread {p['spread_pct']:.2f} %")
PY
  cp -r $D $O/
done 3<<< "$ARMS"
git -C $W checkout -q -f --detach refs/bundles/v9; rm -f $W/bench/cool_repeat.sh $W/bench/pre_burn.sh $W/bench/sample_run.sh $W/bench/nothp.py
echo "wt-v9 restored to c87748cd: $(git -C $W status --short bench | wc -l) changed files in bench"
echo "end $(date -u +%FT%TZ)"

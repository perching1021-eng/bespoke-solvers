#!/usr/bin/env bash
# A-036 scorecard v7: ONE re-time of d1's stock size (np 1, 2, 4; 5 repeats), queued ONLY with orch's OK to the rule stated before it ran:
# job 339's stock np 4 failed the 5 % spread rule (5.7 %). Identical recipe (build-perf-a037, v6 keys + node alpha/beta, OURS_STEPS
# stock=1750, same harness), VARIANT mgf2m7r so job 339's record is kept. Pass -> it replaces d1's stock record in the card (both
# registered, disclosed); fail -> v7 is NOT CLAIMABLE as measured; no second re-time. pimpleFoam control as job 339 (x16 np 4, 3 + 3).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
MACHINE=aniruddh-lab-12900k; SERIES=0.96316; O=$R/results/a037retime-d1
mkdir -p $O
W=$R/results/wt-a037b; git -C $W log --oneline -1 | tee $O/commit.txt
[ "$(git -C $W rev-parse --short HEAD)" = 3b9111d ] || { echo "wt-a037b is not at 3b9111d"; exit 1; }
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
NODE="--set run.grid_alpha_s=5e-7 --set run.grid_beta_s_per_byte=4.7e-10"
ofctl() { local t=$1; echo "-- pimpleFoam control $t $(date -u +%T) load $(cut -d' ' -f1 /proc/loadavg)"
  (cd $W && python3 bench/run_scaling.py --parser openfoam --warmup 5 --machine $MACHINE --slug a037r-ofctl-$t --np 4 --threads 1 --repeats 3 \
    --outdir $O/ofctl-$t --question "A-036 v7 re-time pimpleFoam control ($t): x16 np 4, v4's recipe, against the series value $SERIES s/step" \
    --cmd "SIZE=x16 MPIRUN_FLAGS='--bind-to core --map-by core' cases/channel395/openfoam/run_baseline.sh {np} 25 perf-x16" 2>&1 | tail -n 1); }
# machine state (orch 11:22 (b)): load, governor, mean scaling_cur_freq of cpu0-7, and the queue's thermal.log line (pkg C, P/E MHz, throttle count)
state() { echo "state $1 $(date -u +%FT%TZ): load $(cut -d' ' -f1 /proc/loadavg), governor $(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>/dev/null), cpu0-7 MHz $(for c in 0 1 2 3 4 5 6 7; do cat /sys/devices/system/cpu/cpu$c/cpufreq/scaling_cur_freq 2>/dev/null; done | awk '{s+=$1} END {if (NR) printf "%.0f", s/NR/1000}'), thermal.log: $(grep -v '^#' $R/results/queue/thermal.log | tail -n 1)" | tee -a $O/state.txt; }
COOL=${COOL:-1}   # orch 11:44 UTC: COOL=1. 1: wait until the package is <= 50 C (thermal.log, 1-min samples, at most 10 min) before the stock series
waitcool() { for i in $(seq 20); do local t; t=$(grep -v '^#' $R/results/queue/thermal.log | tail -n 1 | awk '{print $3}'); [ "${t:-99}" -le 50 ] && return 0; sleep 30; done; return 1; }
waitidle() { for i in $(seq 40); do python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.0 else 1)" && return 0; sleep 30; done; return 1; }
state start; waitidle; ofctl pre; state after-ofctl-pre; waitidle
if [ "$COOL" = 1 ]; then waitcool && echo "cool-down: package <= 50 C" || echo "cool-down: TIMEOUT (10 min), going on"; fi
state stock-series-start
echo "== re-time start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
(cd $W && MESH=40x50x48 DIMS=auto OURS_ONLY=1 VARIANT=mgf2m7r BUILD=$R/results/build-perf-a037 OURS_SET="$KEYS $NODE" OURS_STEPS="stock=1750 x4=535 x16=260" \
  bash bench/perf_channel395.sh $MACHINE "stock") > $O/perf.txt 2>&1
echo "perf rc=$?"; state stock-series-end; tail -n 8 $O/perf.txt
grep -v "^#" $R/results/queue/thermal.log | awk -v a="$(head -n 1 $O/perf.txt | grep -o "start [0-9T:-]*Z" | cut -d" " -f2)" '$1 >= a' > $O/thermal-during.txt
waitidle; ofctl post
python3 - $O $SERIES > $O/ofctl-verdict.txt <<'PY'
import json, statistics, sys
from pathlib import Path
O, s = Path(sys.argv[1]), float(sys.argv[2])
t = [r["time_per_step_s"] for k in ("pre", "post") for r in json.loads((O / f"ofctl-{k}" / "record" / "record.json").read_text())["points"][0]["runs"]]
m = statistics.median(t); d = m / s - 1
print(f"control runs {[round(x, 4) for x in t]} median {m:.5f} s/step vs series {s:.5f}: {100*d:+.2f} % -> {'SERIES STANDS' if abs(d) <= 0.03 else 'RE-TIME'}")
PY
cat $O/ofctl-verdict.txt
echo "end $(date -u +%FT%TZ)"

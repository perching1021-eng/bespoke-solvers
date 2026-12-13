#!/usr/bin/env bash
# v8 D1+recip candidate: ONE re-time of the STOCK size (np 1, 2, 4; 5 repeats) on this machine, queued ONLY with orch's OK to the rule sent
# before it ran (msg to orch, O-020). Cause: stock spreads > 5 % (d1 np 2 7.0 %, np 4 6.5 %; lab-4 np 4 7.3 %) with ~5-9 s runs (A-049 made ours
# faster at the pre-registered 1167 steps; the harness guideline is >= ~10 s at np 4) and d1 throttling (+8168 events in the stock series).
# Recipe = jobs 424/425's (d8b53e4 worktree, build-perf-v8d1, v7 keys + momentum.reciprocal + node alpha/beta, same harness, COOL_C 50, 5 repeats)
# except OURS_STEPS stock=2334 (2 x 1167) and VARIANT mgf2m7rcpr (424/425's records are kept). Rule: every re-timed stock point on both machines
# <= 5 % spread -> the re-timed stock series replace both machines' stock series in the card (whole series; both records registered, disclosed);
# any point > 5 % -> the card is NOT CLAIMABLE as measured; no second re-time. pimpleFoam control x16 np 4, 3 + 3, as 424/425. x4/x16 untouched.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
mkdir -p $O
W=$R/results/wt-v8d1; B=$R/results/build-perf-v8d1
git -C $W log --oneline -1 | tee $O/commit.txt
case "$(git -C $W rev-parse HEAD)" in d8b53e4*) ;; *) echo "wt-v8d1 is not at d8b53e4: stop"; exit 1;; esac
[ -x $B/channel395 ] || { echo "no $B/channel395: stop"; exit 1; }
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set momentum.reciprocal=true"
NODE="--set run.grid_alpha_s=5e-7 --set run.grid_beta_s_per_byte=4.7e-10"
ofctl() { local t=$1; echo "-- pimpleFoam control $t $(date -u +%T) load $(cut -d' ' -f1 /proc/loadavg)"
  (cd $W && python3 bench/run_scaling.py --parser openfoam --warmup 5 --machine $MACHINE --slug v8d1r-ofctl-$t --np 4 --threads 1 --repeats 3 \
    --outdir $O/ofctl-$t --question "v8 D1 candidate stock re-time pimpleFoam control ($t): x16 np 4, v4's recipe, against the series value $SERIES s/step" \
    --cmd "SIZE=x16 MPIRUN_FLAGS='--bind-to core --map-by core' cases/channel395/openfoam/run_baseline.sh {np} 25 perf-x16" 2>&1 | tail -n 1); }
state() { echo "state $1 $(date -u +%FT%TZ): load $(cut -d' ' -f1 /proc/loadavg), governor $(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>/dev/null), thermal.log: $(grep -v '^#' $R/results/queue/thermal.log | tail -n 1)" | tee -a $O/state.txt; }
waitidle() { for i in $(seq 40); do python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.0 else 1)" && return 0; sleep 30; done; return 1; }
state start; waitidle; ofctl pre; waitidle
state stock-series-start
echo "== re-time start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
(cd $W && MESH=60x50x48 DIMS=auto OURS_ONLY=1 VARIANT=mgf2m7rcpr BUILD=$B OURS_SET="$KEYS $NODE" OURS_STEPS="stock=2334 x4=357 x16=173" \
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

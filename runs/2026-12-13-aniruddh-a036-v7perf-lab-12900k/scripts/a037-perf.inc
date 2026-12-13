# A-036 scorecard v7 timing (stage 5 of the pre-registration in A-036, approved by orch 09:11 UTC; stage 1 PASS a036-c1-confirmation-noise029;
# step 0 a036-v7-step0-lab-12900k, checked by orch before this is queued). v6's harness and procedure (jobs 336 / 185) on main 3b9111d
# (results/wt-a037b, checked out by step 0; solvers/ == 75d812b): ours only, MESH 40x50x48, stock / x4 / x16 at np 1, 2, 4, 5 repeats,
# run.dims auto with the node's alpha/beta, v6's mg keys, VARIANT=mgf2m7, OURS_STEPS = v6's counts x 410400/96000 (same cell-steps per run).
# pimpleFoam control (unchanged from v5/v6): x16 np 4 with v4's recipe (run_baseline.sh, 25 steps, warmup 5), 3 repeats before and 3 after
# ours' series; median of the 6 within +-3 % of the series value -> the series stands; otherwise re-time the machine's whole pimpleFoam
# series (stock / x4 / x16, np 1, 2, 4, 5 repeats, OF_ONLY) in the same session. Needs: MACHINE, SERIES, O.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
mkdir -p $O
W=$R/results/wt-a037b; git -C $W log --oneline -1 | tee $O/commit.txt
[ "$(git -C $W rev-parse --short HEAD)" = 3b9111d ] || { echo "wt-a037b is not at 3b9111d"; exit 1; }
[ -x $R/results/build-perf-a037/channel395 ] || { echo "build-perf-a037 missing (step 0 builds it)"; exit 1; }
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
NODE="--set run.grid_alpha_s=5e-7 --set run.grid_beta_s_per_byte=4.7e-10"
ofctl() { local t=$1; echo "-- pimpleFoam control $t $(date -u +%T) load $(cut -d' ' -f1 /proc/loadavg)"
  (cd $W && python3 bench/run_scaling.py --parser openfoam --warmup 5 --machine $MACHINE --slug a037-ofctl-$t --np 4 --threads 1 --repeats 3 \
    --outdir $O/ofctl-$t --question "A-036 v7 pimpleFoam control ($t ours' series): x16 np 4, v4's recipe, against the series value $SERIES s/step" \
    --cmd "SIZE=x16 MPIRUN_FLAGS='--bind-to core --map-by core' cases/channel395/openfoam/run_baseline.sh {np} 25 perf-x16" 2>&1 | tail -n 1); }
waitidle() { for i in $(seq 40); do python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.0 else 1)" && return 0; sleep 30; done; return 1; }
waitidle
ofctl pre
waitidle
echo "== perf start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
(cd $W && MESH=40x50x48 DIMS=auto OURS_ONLY=1 VARIANT=mgf2m7 BUILD=$R/results/build-perf-a037 OURS_SET="$KEYS $NODE" OURS_STEPS="stock=1750 x4=535 x16=260" \
  bash bench/perf_channel395.sh $MACHINE "stock x4 x16") > $O/perf.txt 2>&1
echo "perf rc=$?"; tail -n 25 $O/perf.txt
P=$W/results/bench/perf-$MACHINE-m40x50x48-mgf2m7
for f in $(ls -d $P/ours-*/runs/np*-t1-r0 2>/dev/null); do echo "$(basename $(dirname $(dirname $f))) $(basename $f): $(grep -h 'multigrid) auto' $f/log.txt | sed 's/.*INFO \] //' | cut -c1-200)"; done
waitidle
ofctl post
python3 - $O $SERIES > $O/ofctl-verdict.txt <<'PY'
import json, statistics, sys
from pathlib import Path
O, s = Path(sys.argv[1]), float(sys.argv[2])
t = [r["time_per_step_s"] for k in ("pre", "post") for r in json.loads((O / f"ofctl-{k}" / "record" / "record.json").read_text())["points"][0]["runs"]]
m = statistics.median(t); d = m / s - 1
print(f"control runs {[round(x, 4) for x in t]} median {m:.5f} s/step vs series {s:.5f}: {100*d:+.2f} % -> {'SERIES STANDS' if abs(d) <= 0.03 else 'RE-TIME'}")
PY
cat $O/ofctl-verdict.txt
if grep -q "RE-TIME" $O/ofctl-verdict.txt; then
  waitidle
  echo "== pimpleFoam re-time $(date -u +%FT%TZ)"
  (cd $W && MESH=40x50x48 OF_ONLY=1 bash bench/perf_channel395.sh $MACHINE "stock x4 x16") > $O/of-retime.txt 2>&1
  echo "of re-time rc=$?"; tail -n 15 $O/of-retime.txt
fi
echo "end $(date -u +%FT%TZ)"

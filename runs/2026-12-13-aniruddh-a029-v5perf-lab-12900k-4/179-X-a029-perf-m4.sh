#!/usr/bin/env bash
# A-029 scorecard v5 timing on m4 (pre-registration: task A-029, approved by orch 03:18Z; step 0 passed, a029-v5-step0-lab-12900k). v4's harness
# and procedure (d1 job 327 / lab-4 job 166) on main 4a55a18 (results/wt-a029, checked out by step 0): ours only, stock / x4 / x16 at np 1, 2, 4,
# 5 repeats, run.dims auto with the node's alpha/beta (machine config), v4's mg keys, VARIANT=mgf2m5.
# Orch's pre-registered addition: a pimpleFoam control, x16 np 4 with v4's recipe (run_baseline.sh, 25 steps, warmup 5), 3 repeats before and 3 after
# ours' series. If the median of the 6 is within +-3 % of the series value used (0.95684 s/step, lab-4 job 210 perf-of-x16, 2026-12-12T13:42Z), the series stands; otherwise
# this job re-times the machine's whole pimpleFoam series (stock / x4 / x16, np 1, 2, 4, 5 repeats, OF_ONLY) in the same session.
O=$HOME/bespoke-solvers/results/a029perf-m4
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
mkdir -p $O
W=$R/results/wt-a029; git -C $W log --oneline -1 | tee $O/commit.txt
[ "$(git -C $W rev-parse --short HEAD)" = 4a55a18 ] || { echo "wt-a029 is not at 4a55a18"; exit 1; }
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
NODE="--set run.grid_alpha_s=5e-7 --set run.grid_beta_s_per_byte=4.7e-10"
SERIES=0.95684
ofctl() { local t=$1; echo "-- pimpleFoam control $t $(date -u +%T) load $(cut -d' ' -f1 /proc/loadavg)"
  (cd $W && python3 bench/run_scaling.py --parser openfoam --warmup 5 --machine aniruddh-lab-12900k-4 --slug a029-ofctl-$t --np 4 --threads 1 --repeats 3 \
    --outdir $O/ofctl-$t --question "A-029 pimpleFoam control ($t ours' series): x16 np 4, v4's recipe, against the series value $SERIES s/step" \
    --cmd "SIZE=x16 MPIRUN_FLAGS='--bind-to core --map-by core' cases/channel395/openfoam/run_baseline.sh {np} 25 perf-x16" 2>&1 | tail -n 1); }
waitidle() { for i in $(seq 40); do python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.0 else 1)" && return 0; sleep 30; done; return 1; }
waitidle
ofctl pre
waitidle
echo "== perf start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
(cd $W && MESH=60x76x90 DIMS=auto OURS_ONLY=1 VARIANT=mgf2m5 BUILD=$R/results/build-perf-a029 OURS_SET="$KEYS $NODE" \
  bash bench/perf_channel395.sh aniruddh-lab-12900k-4 "stock x4 x16") > $O/perf.txt 2>&1
echo "perf rc=$?"; tail -25 $O/perf.txt
P=$W/results/bench/perf-aniruddh-lab-12900k-4-m60x76x90-mgf2m5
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
  (cd $W && MESH=60x76x90 OF_ONLY=1 bash bench/perf_channel395.sh aniruddh-lab-12900k-4 "stock x4 x16") > $O/of-retime.txt 2>&1
  echo "of re-time rc=$?"; tail -15 $O/of-retime.txt
fi
echo "end $(date -u +%FT%TZ)"

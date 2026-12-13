# O-020 / scorecard v8 CANDIDATE = D1 (60x50x48 per box) with momentum.reciprocal on (Aniruddh via orch 17:19 UTC). Step 0 then timing, on ONE
# machine, nothing else queued during it. Pre-registration: results/v8d1/prereg-v8d1.md (sent to orch before any timing result). v7's procedure
# (a037-step0.inc + a037-perf.inc) with: d8b53e4 (results/v8d1.bundle; main 505b3bc + A-049, solvers/ == 3ce2381, the gates' tree), MESH 60x50x48,
# VARIANT mgf2m7rcp = v7's keys + momentum.reciprocal=true, OURS_STEPS = v7's x 96000/144000 (same cell-steps per run), main's harness with its
# thermal precondition (COOL_C default 50 C). RECORD=0: the labs have no coord checkout; records are fetched and registered from the laptop.
# Step 0 (untimed): build -Werror + ctest; picks at the 9 points; --mpicount at x16 np 4 (30 steps): timing STOPS if any all-to-all is counted.
# Timing: pimpleFoam control (x16 np 4, 3 before + 3 after, +-3 % of the machine's series, else re-time pimpleFoam OF_ONLY in the same session),
# ours stock / x4 / x16 at np 1, 2, 4, 5 repeats. Needs: MACHINE, SERIES, O.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
mkdir -p $O
git fetch -q -f results/v8d1.bundle aniruddh/v8-d1-preview:refs/bundles/v8d1 2>&1 | tail -n 1
[ -d results/wt-v8d1 ] || git worktree add -q --detach results/wt-v8d1 refs/bundles/v8d1
git -C results/wt-v8d1 checkout -q -f --detach refs/bundles/v8d1 && git -C results/wt-v8d1 log --oneline -1 | cut -c1-100 | tee $O/commit.txt
[ "$(git -C results/wt-v8d1 rev-parse --short=7 HEAD)" = d8b53e4 ] || { echo "wt-v8d1 is not at d8b53e4"; exit 1; }
git -C results/wt-v8d1 diff --quiet 3ce2381 HEAD -- solvers/ && echo "solvers/ tree equals 3ce2381 (A-049; the gates' build)" | tee -a $O/commit.txt || { echo "solvers/ differs: stop"; exit 1; }
grep -q COOL_C results/wt-v8d1/bench/perf_channel395.sh || { echo "harness lacks COOL_C: stop"; exit 1; }
W=$R/results/wt-v8d1; B=$R/results/build-perf-v8d1
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -n 30 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed" $O/ctest.log
make -C $W/bench/mpicount > $O/mpicount-build.log 2>&1 || { echo "mpicount build failed"; tail -n 20 $O/mpicount-build.log; exit 1; }
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set momentum.reciprocal=true"
NODE="--set run.grid_alpha_s=5e-7 --set run.grid_beta_s_per_byte=4.7e-10"
waitidle() { for i in $(seq 60); do python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.0 else 1)" && return 0; sleep 30; done; return 1; }
# ---- step 0 ----
G=$O/grids; mkdir -p $G
for s in stock:1:1 x4:2:2 x16:4:4; do IFS=: read -r n ax az <<< "$s"
  python3 $W/solvers/channel395/tools/make_grid.py --nx $((60 * ax)) --ny 50 --nz $((48 * az)) --lx $((4 * ax)) --lz $((2 * az)) -o $G/ours-$n.dat > /dev/null; done
md5sum $G/*.dat > $O/grids.md5
pick() { local tag=$1 np=$2 grid=$3; shift 3
  OMP_NUM_THREADS=1 mpirun -n $np --bind-to core --map-by core $B/channel395 -grid $grid -init laminar --set time.cfl=1.0 --set run.dims=auto $KEYS $NODE \
    -steps 3 -stats 1000000000 -log 1000000000 -save 1000000000 -out $O/pk-$tag "$@" > $O/pk-$tag.stdout 2>&1 || echo "pk-$tag rc=$?"
  echo "pick $tag: $(grep -h 'process grid (multigrid) auto' $O/pk-$tag.stdout | sed 's/.*INFO \] //' | cut -c1-200)"; }
waitidle || { echo "machine not idle"; exit 1; }
echo "== step 0 picks $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
for s in stock x4 x16; do for np in 1 2 4; do pick $s-n$np $np $G/ours-$s.dat; done; done
echo "== step 0 mpicount x16 np 4 $(date -u +%FT%TZ)"
(cd $W && python3 bench/run_scaling.py --machine $MACHINE --slug v8d1-mpicount-x16-m60x50x48-np4 --np 4 --threads 1 --repeats 1 --mpicount \
  --outdir $O/mpc --question "v8 D1 candidate step 0: per-step MPI calls/bytes at x16 np 4 on 60x50x48 boxes (v7 keys + momentum.reciprocal, run.dims auto, node alpha/beta)" \
  --cmd "mpirun -n {np} --bind-to core --map-by core $B/channel395 -grid $G/ours-x16.dat -init laminar --set time.cfl=1.0 --set run.dims=auto $KEYS $NODE -steps 30 -save 1000000000 -stats 1000000000 -log 1000000000 -warmup 5 -out {out}") 2>&1 | tail -n 2
python3 - $O <<'PY' | tee $O/step0-mpi.txt
import json, sys
from pathlib import Path
r = json.load(open(Path(sys.argv[1]) / "mpc" / "record" / "record.json")); run = r["points"][0]["runs"][0]; m = run["mpi"]; st = run["steps"]
f = m["functions"]; a2a = sum(v["calls"]["mean"] for k, v in f.items() if "lltoall" in k)
print(f"step0 mpi per rank per step ({st} steps): " + ", ".join(f"{k} {v['calls']['mean'] / st:.1f}" for k, v in sorted(f.items())) + f"; all-to-all calls {a2a}")
print("STEP0 ALLTOALL " + ("NONE" if a2a == 0 else "FOUND"))
PY
grep -q "STEP0 ALLTOALL NONE" $O/step0-mpi.txt || { echo "step 0: all-to-alls counted or no record: timing NOT run"; exit 1; }
# ---- timing ----
ofctl() { local t=$1; echo "-- pimpleFoam control $t $(date -u +%T) load $(cut -d' ' -f1 /proc/loadavg)"
  (cd $W && python3 bench/run_scaling.py --parser openfoam --warmup 5 --machine $MACHINE --slug v8d1-ofctl-$t --np 4 --threads 1 --repeats 3 \
    --outdir $O/ofctl-$t --question "v8 D1 candidate pimpleFoam control ($t ours' series): x16 np 4, v4's recipe, against the series value $SERIES s/step" \
    --cmd "SIZE=x16 MPIRUN_FLAGS='--bind-to core --map-by core' cases/channel395/openfoam/run_baseline.sh {np} 25 perf-x16" 2>&1 | tail -n 1); }
waitidle; ofctl pre
waitidle
echo "== perf start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
(cd $W && MESH=60x50x48 DIMS=auto OURS_ONLY=1 VARIANT=mgf2m7rcp BUILD=$B OURS_SET="$KEYS $NODE" OURS_STEPS="stock=1167 x4=357 x16=173" \
  bash bench/perf_channel395.sh $MACHINE "stock x4 x16") > $O/perf.txt 2>&1
echo "perf rc=$?"; tail -n 25 $O/perf.txt
P=$W/results/bench/perf-$MACHINE-m60x50x48-mgf2m7rcp
for f in $(ls -d $P/ours-*/runs/np*-t1-r0 2>/dev/null); do echo "$(basename $(dirname $(dirname $f))) $(basename $f): $(grep -h 'multigrid) auto' $f/log.txt | sed 's/.*INFO \] //' | cut -c1-200)"; done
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
if grep -q "RE-TIME" $O/ofctl-verdict.txt; then
  waitidle
  echo "== pimpleFoam re-time $(date -u +%FT%TZ)"
  (cd $W && MESH=60x50x48 OF_ONLY=1 bash bench/perf_channel395.sh $MACHINE "stock x4 x16") > $O/of-retime.txt 2>&1
  echo "of re-time rc=$?"; tail -n 15 $O/of-retime.txt
fi
echo "end $(date -u +%FT%TZ)"

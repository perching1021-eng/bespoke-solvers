#!/usr/bin/env bash
# A-042 (commit c6def95): fused reductions, build + full ctest (test_mg 3h; restart_test reductions-fused) + mpicount all-reduces per step
# on vs off (x16 np 8, 2x1x4 auto; 40-step minus 20-step runs). No timing. lab-2.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a042-check-m2; mkdir -p $O
git fetch -q -f results/a042.bundle aniruddh/A-042-fused-reductions:refs/bundles/a042 2>&1 | tail -n 1
[ -d results/wt-a042 ] || git worktree add -q --detach results/wt-a042 refs/bundles/a042
git -C results/wt-a042 checkout -q -f --detach refs/bundles/a042 && git -C results/wt-a042 log --oneline -1 | cut -c1-100 | tee $O/commit.txt
[ "$(git -C results/wt-a042 rev-parse --short HEAD)" = c6def95 ] || { echo "wt-a042 is not at c6def95"; exit 1; }
W=$R/results/wt-a042; B=$R/results/build-a042
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; grep -m5 -B2 -A8 "error" $O/build.log | head -n 40; exit 1; }
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
waitidle || { echo "machine not idle"; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed|^[0-9 /]*Test +#.*(Failed|\*\*\*)" $O/ctest.log
grep -h "reductions-fused\|projection-fused" $O/ctest.log | cut -c1-200
grep -h "A-042" $B/test-out/m2-mg*.log 2>/dev/null | cut -c1-200 | sort | uniq -c
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
G=$O/grid-x16.dat; python3 $W/solvers/channel395/tools/make_grid.py --nx 160 --ny 50 --nz 192 --lx 16 --lz 8 -o $G > /dev/null
make -s -C $W/bench/mpicount libmpicount.so > $O/mpicount-build.log 2>&1 || echo "mpicount build failed"
for rf in true false; do for st in 20 40; do out=$O/mpc-rf$rf-s$st
  OMP_NUM_THREADS=1 mpirun -n 8 --bind-to core --map-by core -x LD_PRELOAD=$W/bench/mpicount/libmpicount.so -x MPICOUNT_DIR=$out $B/channel395 -grid $G -init laminar \
    --set time.cfl=1.0 --set run.dims=auto $KEYS --set poisson.reductions_fused=$rf -steps $st -warmup 5 -stats 1000000000 -log 1000000000 -save 1000000000 -out $out > $out.stdout 2>&1 || echo "run rf$rf s$st rc=$?"
done; done
python3 - $O <<'PY'
import json, sys
from pathlib import Path
O = Path(sys.argv[1])
def f(rf, st):
    j = json.loads((O / f"mpc-rf{rf}-s{st}" / "mpicount.json").read_text())
    return {n: (v["calls"]["mean"], v["bytes"]["mean"]) for n, v in j["functions"].items()}
per = {}
for rf in ("true", "false"):
    a, b = f(rf, 40), f(rf, 20)
    per[rf] = {n: ((a[n][0] - b.get(n, (0, 0))[0]) / 20, (a[n][1] - b.get(n, (0, 0))[1]) / 20) for n in a}
print("x16 np 8 (2x1x4 auto): per rank (mean) per step, reductions_fused true vs false")
for n in sorted(set(per["true"]) | set(per["false"])):
    c1, b1 = per["true"].get(n, (0, 0)); c0, b0 = per["false"].get(n, (0, 0))
    if c1 or c0: print(f"  {n:10s} calls {c1:9.2f} vs {c0:9.2f}   bytes {b1:12.0f} vs {b0:12.0f}")
(O / "mpc-per-step.json").write_text(json.dumps(per, indent=1) + "\n")
for rf in ("true", "false"):
    r = json.loads((O / f"mpc-rf{rf}-s40" / "run.json").read_text())["results"]
    print(f"  run.json reductions_fused {rf}: allreduces_per_step {r.get('allreduces_per_step')}")
PY
echo "end $(date -u +%FT%TZ)"

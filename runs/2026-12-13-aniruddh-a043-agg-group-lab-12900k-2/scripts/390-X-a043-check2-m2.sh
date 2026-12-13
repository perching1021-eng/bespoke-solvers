#!/usr/bin/env bash
# A-043 (commit 5f1e230; rerun of job 389 with test 3j's fix and mpicount written into the run dirs, as job 376): poisson.mg_agg_group. Full ctest (warnings as errors; test_mg 3j), then per layout (x16 mesh 160x50x192:
# 4x1x2 np 8 and 4x1x4 np 16; stock 40x50x48: 4x1x2 np 8): mpicount per step (40 - 20 steps) with mg_agg_group 2 vs 4, and restart.bin
# after 40 steps (v7 multigrid keys) agg 4 vs 2 and the branch default vs main a674e2a. lab-2. np 16 uses E-cores too: counts and
# bitwise checks only, no timing.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a043-check2-m2; mkdir -p $O; : > $O/commit.txt
git fetch -q -f results/a043.bundle aniruddh/A-043-mg-agg-group:refs/bundles/a043 refs/remotes/origin/main:refs/bundles/main 2>&1 | tail -n 1
for v in a043:5f1e230 main:a674e2a; do IFS=: read -r n c <<< "$v"
  [ -d results/wt-$n ] || git worktree add -q --detach results/wt-$n refs/bundles/$n
  git -C results/wt-$n checkout -q -f --detach refs/bundles/$n && git -C results/wt-$n log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
  case "$(git -C results/wt-$n rev-parse HEAD)" in $c*) ;; *) echo "wt-$n is not at $c"; exit 1 ;; esac
  cmake -S results/wt-$n/solvers/channel395 -B results/build-$n-c -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build-$n.log 2>&1 \
    && cmake --build results/build-$n-c -j 16 >> $O/build-$n.log 2>&1 || { echo "build $n failed"; tail -n 20 $O/build-$n.log; exit 1; }
done
echo "== ctest a043 $(date -u +%FT%TZ)"; ctest --test-dir results/build-a043-c --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"
grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log
grep -h "A-043\|layout independence" results/build-a043-c/test-out/m2-mg*.log 2>/dev/null | cut -c1-220 | sort | uniq -c
W=$R/results/wt-a043
make -s -C $W/bench/mpicount libmpicount.so > $O/mpicount-build.log 2>&1 || echo "mpicount build failed"
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
python3 $W/solvers/channel395/tools/make_grid.py --nx 40 --ny 50 --nz 48 --lx 4 --lz 2 -o $O/grid-stock.dat > /dev/null
python3 $W/solvers/channel395/tools/make_grid.py --nx 160 --ny 50 --nz 192 --lx 16 --lz 8 -o $O/grid-x16.dat > /dev/null
one() { local b=$1 tag=$2 np=$3 grid=$4 st=$5 extra=$6 pre=${7:-} out=$O/run-$1-$2-s$5
  OMP_NUM_THREADS=1 mpirun -n $np --bind-to core --map-by core $pre $R/results/build-$b-c/channel395 -grid $grid -init laminar --set time.cfl=1.0 \
    $KEYS $extra -steps $st -warmup 5 -stats 1000000000 -log 1000000000 -save $st -out $out > $out.stdout 2>&1 || echo "run $b $tag s$st rc=$?"; }
cmpr() { cmp -s $1/restart.bin $2/restart.bin && echo IDENTICAL || echo DIFFERS; }
for s in x16:8:2 x16:16:4 stock:8:2 stock:16:4; do IFS=: read -r g np pz <<< "$s"; L="--set run.px=4 --set run.dims=1,$pz"
  one main $g-np$np $np $O/grid-$g.dat 40 "$L"
  for a in 2 4; do for st in 20 40; do
    one a043 $g-np$np-agg$a $np $O/grid-$g.dat $st "$L --set poisson.mg_agg_group=$a" "-x LD_PRELOAD=$W/bench/mpicount/libmpicount.so -x MPICOUNT_DIR=$O/run-a043-$g-np$np-agg$a-s$st"
  done; grep -h "multigrid\|levels" $O/run-a043-$g-np$np-agg$a-s40/log.txt 2>/dev/null | head -n 2 | cut -c1-240; done
  one a043 $g-np$np-default $np $O/grid-$g.dat 40 "$L"
  echo "$g np $np (4x1x$pz): agg 4 vs 2: restart.bin $(cmpr $O/run-a043-$g-np$np-agg4-s40 $O/run-a043-$g-np$np-agg2-s40);" \
       "branch default vs main: $(cmpr $O/run-a043-$g-np$np-default-s40 $O/run-main-$g-np$np-s40);" \
       "agg 2 (explicit) vs main: $(cmpr $O/run-a043-$g-np$np-agg2-s40 $O/run-main-$g-np$np-s40)"
done
python3 - $O <<'PY'
import json, sys
from pathlib import Path
O = Path(sys.argv[1])
def f(tag, st):
    j = json.loads((O / f"run-a043-{tag}-s{st}" / "mpicount.json").read_text())
    return {n: (v["calls"]["mean"], v["bytes"]["mean"], v["calls"].get("max", v["calls"]["mean"])) for n, v in j["functions"].items()}
res = {}
for lay in ("x16-np8", "x16-np16", "stock-np8", "stock-np16"):
    per = {}
    for a in ("2", "4"):
        tag = f"{lay}-agg{a}"
        try: x, y = f(tag, 40), f(tag, 20)
        except Exception as e: print(lay, a, "missing", e); continue
        per[a] = {n: ((x[n][0] - y.get(n, (0, 0, 0))[0]) / 20, (x[n][1] - y.get(n, (0, 0, 0))[1]) / 20, (x[n][2] - y.get(n, (0, 0, 0))[2]) / 20) for n in x}
    res[lay] = per
    if len(per) < 2: continue
    print(f"{lay}: per rank per step (mean calls, max calls over ranks, mean bytes), mg_agg_group 4 vs 2")
    for n in sorted(set(per["4"]) | set(per["2"])):
        c4, b4, m4 = per["4"].get(n, (0, 0, 0)); c2, b2, m2 = per["2"].get(n, (0, 0, 0))
        if c4 or c2: print(f"  {n:12s} calls {c4:8.2f} vs {c2:8.2f}  max {m4:8.2f} vs {m2:8.2f}  bytes {b4:12.0f} vs {b2:12.0f}")
(O / "mpc-per-step.json").write_text(json.dumps(res, indent=1) + "\n")
for lay in ("x16-np8", "x16-np16", "stock-np8", "stock-np16"):
    for a in ("2", "4"):
        p = O / f"run-a043-{lay}-agg{a}-s40" / "run.json"
        if p.exists():
            j = json.loads(p.read_text()); r = j.get("results", {}); i = j.get("info", {})
            print(f"  {lay} agg {a}: levels {i.get('poisson_mg_levels')} info.agg {i.get('poisson_mg_agg_group')} span {r.get('mg_span_ratio')} grid {i.get('process_grid')}")
PY
echo "end $(date -u +%FT%TZ)"

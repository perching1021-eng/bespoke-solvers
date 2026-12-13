#!/usr/bin/env bash
# A-042 merge tip cd4aa62 (origin/main d5b3e50 merged in) vs main d5b3e50: the PR lands opt-in (poisson.reductions_fused default false),
# so the default path must be main's, bitwise. Release builds of both, -march=native, warnings as errors; full ctest of the PR; v7 keys,
# 40 steps from laminar, cmp restart.bin: stock np 4 (auto 1x1x4) and x16 np 8 (auto 2x1x4); the PR with the key unset and false; plus
# the PR with the key true (expected to differ by rounding, shown for scale). No timing. lab-2.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a042-vsmain-m2; mkdir -p $O; : > $O/commit.txt
git fetch -q -f results/a042m.bundle aniruddh/A-042-fused-reductions:refs/bundles/a042m refs/remotes/origin/main:refs/bundles/main 2>&1 | tail -n 1
for v in a042m:cd4aa62 main:d5b3e50; do IFS=: read -r n c <<< "$v"
  [ -d results/wt-$n ] || git worktree add -q --detach results/wt-$n refs/bundles/$n
  git -C results/wt-$n checkout -q -f --detach refs/bundles/$n && git -C results/wt-$n log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
  [ "$(git -C results/wt-$n rev-parse --short HEAD)" = $c ] || { echo "wt-$n is not at $c"; exit 1; }
  cmake -S results/wt-$n/solvers/channel395 -B results/build-$n-vm -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build-$n.log 2>&1 \
    && cmake --build results/build-$n-vm -j 16 >> $O/build-$n.log 2>&1 || { echo "build $n failed"; tail -n 20 $O/build-$n.log; exit 1; }
done
echo "== ctest a042m $(date -u +%FT%TZ)"; ctest --test-dir results/build-a042m-vm --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"
grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log
grep -hE "^(PASS|FAIL) +(reductions-fused|node-blocks)" $O/ctest.log
grep -hE "^ +[0-9]+ (PASS|FAIL) .*(A-042|A-039)" $O/ctest.log | cut -c1-200
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
waitidle || { echo "machine not idle"; exit 1; }
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
W=$R/results/wt-main
python3 $W/solvers/channel395/tools/make_grid.py --nx 40 --ny 50 --nz 48 --lx 4 --lz 2 -o $O/grid-stock.dat > /dev/null
python3 $W/solvers/channel395/tools/make_grid.py --nx 160 --ny 50 --nz 192 --lx 16 --lz 8 -o $O/grid-x16.dat > /dev/null
one() { local b=$1 tag=$2 np=$3 grid=$4 extra=$5 out=$O/run-$1-$2
  OMP_NUM_THREADS=1 mpirun -n $np --bind-to core --map-by core $R/results/build-$b-vm/channel395 -grid $grid -init laminar --set time.cfl=1.0 \
    --set run.dims=auto $KEYS $extra -steps 40 -warmup 5 -stats 1000000000 -log 1000000000 -save 40 -out $out > $out.stdout 2>&1 || echo "run $b $tag rc=$?"; }
for s in stock:4 x16:8; do IFS=: read -r g np <<< "$s"
  one main $g $np $O/grid-$g.dat ""
  one a042m $g-unset $np $O/grid-$g.dat ""
  one a042m $g-off $np $O/grid-$g.dat "--set poisson.reductions_fused=false"
  one a042m $g-on $np $O/grid-$g.dat "--set poisson.reductions_fused=true"
  for t in unset off on; do
    if cmp -s $O/run-main-$g/restart.bin $O/run-a042m-$g-$t/restart.bin; then r=IDENTICAL; else r=DIFFERS; fi
    d=$(python3 - $O/run-main-$g/restart.bin $O/run-a042m-$g-$t/restart.bin <<'ENDPY'
import sys
from array import array
a, b = array("d"), array("d")
a.frombytes(open(sys.argv[1], "rb").read()); b.frombytes(open(sys.argv[2], "rb").read())
print(f"max |diff| {max(abs(x - y) for x, y in zip(a, b)):.1e}" if len(a) == len(b) and a else "sizes differ")
ENDPY
)
    echo "$g np $np: main vs PR key $t: restart.bin $r ($d)"
  done
  for t in main:$g a042m:$g-unset a042m:$g-on; do IFS=: read -r b tg <<< "$t"
    python3 -c "import json,sys; r=json.load(open(sys.argv[1]))['results']; print(f'  {sys.argv[2]}: allreduces_per_step', r.get('allreduces_per_step'))" $O/run-$b-$tg/run.json $b-$tg
  done
done
echo "end $(date -u +%FT%TZ)"

#!/usr/bin/env bash
# PR #137 (A-039 stage 1, branch tip 2570d02) vs main (7d496b3, the v7 solver): does lerp2 (explicit std::fma in prolongation) change
# rounding in the default build? (orch 13:35 UTC). Release builds of both, -march=native (the default), warnings as errors; v7 keys,
# 40 steps from laminar, cmp restart.bin: stock np 4 (auto 1x1x4) and x16 np 8 (auto 2x1x4); the PR with mg_ghost_interp true (its
# default) and false. No timing. lab-2.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a039-vsmain-m2; mkdir -p $O
git fetch -q -f results/a039m.bundle aniruddh/A-039-ghost-interp:refs/bundles/a039 refs/remotes/origin/main:refs/bundles/main 2>&1 | tail -n 1
for v in a039:2570d02 main:7d496b3; do IFS=: read -r n c <<< "$v"
  [ -d results/wt-$n ] || git worktree add -q --detach results/wt-$n refs/bundles/$n
  git -C results/wt-$n checkout -q -f --detach refs/bundles/$n && git -C results/wt-$n log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
  [ "$(git -C results/wt-$n rev-parse --short HEAD)" = $c ] || { echo "wt-$n is not at $c"; exit 1; }
  cmake -S results/wt-$n/solvers/channel395 -B results/build-$n-vm -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build-$n.log 2>&1 \
    && cmake --build results/build-$n-vm -j 16 >> $O/build-$n.log 2>&1 || { echo "build $n failed"; tail -n 20 $O/build-$n.log; exit 1; }
done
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
  one a039 $g-gi1 $np $O/grid-$g.dat "--set poisson.mg_ghost_interp=true"
  one a039 $g-gi0 $np $O/grid-$g.dat "--set poisson.mg_ghost_interp=false"
  for t in gi1 gi0; do
    if cmp -s $O/run-main-$g/restart.bin $O/run-a039-$g-$t/restart.bin; then r=IDENTICAL; else r=DIFFERS; fi
    echo "$g np $np (grid$(grep -ho 'process grid (multigrid): [0-9x ]*' $O/run-main-$g.stdout | head -n 1 | cut -d: -f2)): main vs PR $t: restart.bin $r"
  done
  python3 - $O/run-main-$g/restart.bin $O/run-a039-$g-gi1/restart.bin <<'ENDPY'
import sys
a, b = (open(p, 'rb').read() for p in sys.argv[1:3])
n = min(len(a), len(b)); d = sum(1 for i in range(0, n, 8) if a[i:i+8] != b[i:i+8])
print(f"  main vs PR gi1: {len(a)} vs {len(b)} bytes, {d} of {n // 8} 8-byte words differ")
ENDPY
done
echo "end $(date -u +%FT%TZ)"

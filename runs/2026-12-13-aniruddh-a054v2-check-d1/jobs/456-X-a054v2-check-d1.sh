#!/usr/bin/env bash
# A-054 v2 (b71bc05: default mg_fp64_shift 2^-16; on A-053 96f2b99), untimed, d1. Pre-registered to orch 2026-12-13 20:54 UTC (rule unchanged from v1, record a054-check-d1).
# 1. Build -Werror a054 and its base a053; full ctest on a054 (test_mg 3l: no FP64 level on the test meshes, FP64 convergence on the
#    scaled problem, layout independence, level 0 below -> FP64 bitwise; 1-8 ranks).
# 2. Bitwise: restart.bin after 40 steps, a054 vs a053, v7 keys, on the scorecard meshes stock 40x50x48, x4 80x50x96 (8 x 4),
#    x16 160x50x192 (16 x 8) and the timing x16 240x50x192, at np 1, 2, 4; plus all four levers (v8 keys) at np 4. The hierarchy line
#    must not name an FP64 level.
# 3. The ITEM 3 probe (probe_mg_fp32.cpp, unchanged) linked against a054: Ny 50 and 76 at p 1e4, 1e5, 1e6 (emulated weak problem,
#    320 x Ny x 384, Lx = 8 sqrt(p), Lz = 4 sqrt(p), np 4 2x1x2). Accept (task A-054): mixed's 2-cycle residual within 2x of FP64's at
#    1e5 and 1e6 and no divergence over 10 cycles; 1e3, 1e4, 3e4 informational (desk: FP64 from level 4/3, 2/2, 1/1, 0/0 at >= 1e5).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a054v2-check-d1; mkdir -p $O; : > $O/commit.txt
git fetch -q -f results/a054.bundle aniruddh/A-054-mg-fp64-shift-levels:refs/bundles/a054 aniruddh/A-053-mg-e1-fp32:refs/bundles/a053 2>&1 | tail -n 1
for v in a054:refs/bundles/a054:b71bc05 a053:refs/bundles/a053:96f2b99; do IFS=: read -r n ref c <<< "$v"
  [ -d results/wt-$n ] || git worktree add -q --detach results/wt-$n $ref
  git -C results/wt-$n checkout -q -f --detach $ref && git -C results/wt-$n log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
  case "$(git -C results/wt-$n rev-parse HEAD)" in $c*) ;; *) echo "wt-$n is not at $c"; exit 1 ;; esac
  cmake -S results/wt-$n/solvers/channel395 -B results/build-$n-c -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build-$n.log 2>&1 \
    && cmake --build results/build-$n-c -j 16 >> $O/build-$n.log 2>&1 || { echo "build $n failed"; tail -n 20 $O/build-$n.log; exit 1; }
done
echo "== ctest a054 $(date -u +%FT%TZ)"; ctest --test-dir results/build-a054-c --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"
grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log
grep -h "A-054" results/build-a054-c/test-out/m2-mg*.log 2>/dev/null | sort | uniq -c | cut -c1-260
V7="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set time.cfl=1.0"
ALL="--set momentum.reciprocal=true --set projection.reciprocal=true --set momentum.tendency_fp32=true --set momentum.fused_stage=true"
MG=results/wt-a053/solvers/channel395/tools/make_grid.py
python3 $MG --nx 40 --ny 50 --nz 48 -o $O/grid-stock.dat > /dev/null
python3 $MG --nx 80 --ny 50 --nz 96 --lx 8 --lz 4 -o $O/grid-x4.dat > /dev/null
python3 $MG --nx 160 --ny 50 --nz 192 --lx 16 --lz 8 -o $O/grid-x16.dat > /dev/null
python3 $MG --nx 240 --ny 50 --nz 192 --lx 16 --lz 8 -o $O/grid-x16t.dat > /dev/null
md5sum $O/grid-*.dat > $O/grids.md5
one() { local b=$1 tag=$2 np=$3 grid=$4; shift 4; local out=$O/run-$b-$tag
  OMP_NUM_THREADS=1 mpirun -n $np --map-by core --bind-to core $R/results/build-$b-c/channel395 -grid $grid -init laminar $V7 "$@" \
    -steps 40 -warmup 5 -stats 1000000000 -log 1000000000 -save 40 -out $out > $out.stdout 2>&1 || echo "run $b $tag rc=$?"; }
same() { cmp -s $O/run-$1/restart.bin $O/run-$2/restart.bin && echo IDENTICAL || echo DIFFERS; }
echo "== bitwise $(date -u +%FT%TZ)"
for m in stock x4 x16 x16t; do
  for np in 1 2 4; do one a053 $m-$np $np $O/grid-$m.dat; one a054 $m-$np $np $O/grid-$m.dat
    echo "$m np $np v7 keys: a054 vs a053 restart.bin $(same a054-$m-$np a053-$m-$np); FP64 levels named: $(grep -c 'FP64 from level\|FP64: level 0' $O/run-a054-$m-$np.stdout)"; done
  one a053 $m-all 4 $O/grid-$m.dat $ALL; one a054 $m-all 4 $O/grid-$m.dat $ALL
  echo "$m np 4 all four levers: a054 vs a053 restart.bin $(same a054-$m-all a053-$m-all)"
done
grep -h "poisson_mg_fp64_shift" $O/run-a054-x16-4/run.json | tr -s ' ' | head -n 1
grep -h "levels\|hierarchy" $O/run-a054-x16-4.stdout | head -n 2 | cut -c1-220
B=results/build-a054-c
FI=$(grep "^FFTW3_INCLUDE_DIR:" $B/CMakeCache.txt | cut -d= -f2); FL=$(grep "^FFTW3_LIBRARY:" $B/CMakeCache.txt | cut -d= -f2)
mpicxx -std=c++17 -O3 -march=native -fopenmp -Wall -Wextra -Werror -I results/wt-a054/solvers/channel395/src -I "$FI" results/item3/probe_mg_fp32.cpp \
  $B/libchan_solver.a "$FL" -o $O/probe_mg_fp32 > $O/probe-build.log 2>&1 || { echo "probe build failed"; head -n 30 $O/probe-build.log; exit 1; }
md5sum results/item3/probe_mg_fp32.cpp | tee -a $O/commit.txt
echo "== probe $(date -u +%FT%TZ)"
for ny in 50 76; do for p in 1000 10000 30000 100000 1000000; do
  read -r lx lz < <(python3 -c "import math; s=math.sqrt($p); print(repr(8*s), repr(4*s))")
  G=$O/grid-ny$ny-p$p.dat
  python3 $MG --nx 320 --ny $ny --nz 384 --lx $lx --lz $lz -o $G > /dev/null
  echo "== Ny $ny p $p (Lx $lx, Lz $lz) $(date -u +%T)"
  OMP_NUM_THREADS=1 mpirun -n 4 --map-by core --bind-to core $O/probe_mg_fp32 $G 2,1,2 10 > $O/out-ny$ny-p$p.txt 2>&1 || echo "probe rc=$? (Ny $ny p $p)"
  grep -E "levels:|cycles  2 |cycles 10 |NOT FINITE" $O/out-ny$ny-p$p.txt | cut -c1-200
done; done
rm -f $O/grid-ny*.dat
for d in $O/run-*/; do rm -f "${d:?}"restart.bin; done
echo "end $(date -u +%FT%TZ)"

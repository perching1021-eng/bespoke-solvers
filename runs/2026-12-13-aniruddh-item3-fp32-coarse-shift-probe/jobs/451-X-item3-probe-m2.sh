#!/usr/bin/env bash
# External review ITEM 3 probe (untimed, lab-2; pre-registered in results/item3/prereg.md, sent to orch before this ran).
# main 52785b5 built Release; results/item3/probe_mg_fp32.cpp linked against its chan_solver. Emulated weak problem at p: 320 x Ny x 384
# (8 x 8 boxes of 40 x 48), Lx = 8 sqrt(p), Lz = 4 sqrt(p), y graded 10.7028; p in {16 (control: the true box size), 1e3, 1504, 1e4, 1e5,
# 1e6}, Ny in {50, 76}; np 4 on a 2 x 1 x 2 grid; FP64 and mixed, relative residual after 1..10 V(2,1) cycles from zero.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/item3-probe-m2; mkdir -p $O; : > $O/commit.txt
git fetch -q -f results/ofhyg.bundle aniruddh/O-018-of-timing-hygiene:refs/bundles/ofhyg 2>&1 | tail -n 1
n=main53; [ -d results/wt-$n ] || git worktree add -q --detach results/wt-$n 52785b5
git -C results/wt-$n checkout -q -f --detach 52785b5 && git -C results/wt-$n log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
case "$(git -C results/wt-$n rev-parse HEAD)" in 52785b5*) ;; *) echo "wt-$n is not at 52785b5"; exit 1 ;; esac
B=results/build-$n-c
[ -x $B/channel395 ] || { cmake -S results/wt-$n/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 \
  && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -n 20 $O/build.log; exit 1; }; }
FI=$(grep "^FFTW3_INCLUDE_DIR:" $B/CMakeCache.txt | cut -d= -f2); FL=$(grep "^FFTW3_LIBRARY:" $B/CMakeCache.txt | cut -d= -f2)
mpicxx -std=c++17 -O3 -march=native -fopenmp -Wall -Wextra -Werror -I results/wt-$n/solvers/channel395/src -I "$FI" results/item3/probe_mg_fp32.cpp \
  $B/libchan_solver.a "$FL" -o $O/probe_mg_fp32 > $O/probe-build.log 2>&1 || { echo "probe build failed"; cat $O/probe-build.log | head -n 30; exit 1; }
md5sum results/item3/probe_mg_fp32.cpp | tee -a $O/commit.txt
echo "== start $(date -u +%FT%TZ)"
for ny in 50 76; do for p in 16 1000 1504 10000 100000 1000000; do
  read -r lx lz < <(python3 -c "import math; s=math.sqrt($p); print(repr(8*s), repr(4*s))")
  G=$O/grid-ny$ny-p$p.dat
  python3 results/wt-$n/solvers/channel395/tools/make_grid.py --nx 320 --ny $ny --nz 384 --lx $lx --lz $lz -o $G > /dev/null
  echo "== Ny $ny p $p (Lx $lx, Lz $lz) $(date -u +%T)"
  OMP_NUM_THREADS=1 mpirun -n 4 --map-by pe-list=0,1,2,3:ordered $O/probe_mg_fp32 $G 2,1,2 10 > $O/out-ny$ny-p$p.txt 2>&1 || echo "probe rc=$? (Ny $ny p $p)"
  grep -E "cycles  2 |cycles 10 |NOT FINITE" $O/out-ny$ny-p$p.txt
done; done
rm -f $O/grid-*.dat
echo "end $(date -u +%FT%TZ)"

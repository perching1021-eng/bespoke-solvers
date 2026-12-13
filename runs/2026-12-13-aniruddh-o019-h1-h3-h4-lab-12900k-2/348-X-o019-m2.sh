#!/usr/bin/env bash
# O-019 (why ours needs more cells than pimpleFoam for the gates): diagnostics pre-registered in the O-019 task note (06:2x UTC). Untimed.
# Build: aniruddh/O-019-face-variance 03e8e12 (main 4ce3d82 + face-variance statistics; profile.csv unchanged) from results/o019.bundle.
# Lane A (P-cores 5-7): R1 v4 acc recipe (expect profile.csv identical to v4's), R5 big box 64x50x96 in 6.4x2x3.2 from laminar.
# Lane B (P-cores 2-4): R2 z2 from t017 z2-s1, R3 stock from t017 stock-s1 (Cw 0.325), R6/R7 stock Cw 0.5/0.2, R4 control 40x50x60 4x2x2 from laminar.
O=$HOME/bespoke-solvers/results/o019run
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
mkdir -p $O
git fetch -q -f results/o019.bundle aniruddh/O-019-face-variance:refs/bundles/o019 2>&1 | tail -1
[ -d results/wt-o019 ] || git worktree add -q --detach results/wt-o019 refs/bundles/o019
git -C results/wt-o019 checkout -q -f --detach refs/bundles/o019 && git -C results/wt-o019 log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-o019; B=$R/results/build-o019; I=$R/results/o019/in
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
echo "== ctest outputs+restart $(date -u +%FT%TZ)"; ctest --test-dir $B -R "solver_outputs|solver_restart" --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed|Check 8|profile_face|FAIL" $O/ctest.log | head -n 8
python3 $W/solvers/channel395/tools/make_grid.py --nx 40 --ny 50 --nz 60 -o $O/grid-40x50x60.dat > /dev/null
python3 $W/solvers/channel395/tools/make_grid.py --nx 64 --ny 50 --nz 96 --lx 6.4 --lz 3.2 -o $O/grid-64x50x96-big.dat > /dev/null
md5sum $I/* $O/grid-*.dat $R/results/o016/in/restart.bin > $O/in.md5
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
go() { local tag=$1 pes=$2; shift 2
  echo "-- $tag start $(date -u +%T)"
  OMP_NUM_THREADS=1 mpirun -n 3 --map-by pe-list=$pes:ordered $B/channel395 "$@" -log 250 -out $O/$tag > $O/$tag.stdout 2>&1
  echo "-- $tag rc=$? $(cat $O/$tag/restart.txt 2>/dev/null) end $(date -u +%T)"; }
laneA() {
  go R1-acc 5,6,7 -grid $R/results/o016/in/grid-60x76x90.dat --set time.cfl=1.0 --set run.dims=1,3 $KEYS \
    -init restart:$R/results/o016/in/restart.bin -steps 18923 -stats 1183 -every 12 -save 100000000
  go R5-big 5,6,7 -grid $O/grid-64x50x96-big.dat --set time.cfl=1.0 -init laminar -steps 29600 -stats 18500 -every 7 -save 29600
}
laneB() {
  go R2-z2 2,3,4 -grid $I/grid-z2.dat --set time.cfl=1.0 -init restart:$I/z2-s1/restart.bin -steps 11030 -stats 0 -every 7 -save 11030
  go R3-stock 2,3,4 -grid $B/case/grid.dat --set time.cfl=1.0 -init restart:$I/stock-s1/restart.bin -steps 13540 -stats 3390 -every 7 -save 13540
  go R6-cw05 2,3,4 -grid $B/case/grid.dat --set time.cfl=1.0 --set sgs.cw=0.5 -init restart:$I/stock-s1/restart.bin -steps 13540 -stats 3390 -every 7 -save 13540
  go R7-cw02 2,3,4 -grid $B/case/grid.dat --set time.cfl=1.0 --set sgs.cw=0.2 -init restart:$I/stock-s1/restart.bin -steps 13540 -stats 3390 -every 7 -save 13540
  go R4-ctl 2,3,4 -grid $O/grid-40x50x60.dat --set time.cfl=1.0 -init laminar -steps 29600 -stats 18500 -every 7 -save 29600
}
echo "== runs start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
laneA > $O/laneA.txt 2>&1 &
laneB > $O/laneB.txt 2>&1 &
wait
cat $O/laneA.txt $O/laneB.txt
V=$R/results/v4-m2/acc
cmp -s $O/R1-acc/profile.csv $V/profile.csv && echo "R1 profile.csv IDENTICAL to v4 acc" || echo "R1 profile.csv DIFFERS from v4 acc ($(cmp $O/R1-acc/profile.csv $V/profile.csv 2>&1 | head -1))"
cmp -s $O/R1-acc/restart.bin $V/restart.bin && echo "R1 restart.bin IDENTICAL to v4 acc" || echo "R1 restart.bin DIFFERS from v4 acc"
echo "end $(date -u +%FT%TZ)"

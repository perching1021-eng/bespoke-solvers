#!/usr/bin/env bash
# A-036 (pre-registration v2 in the task, 2026-12-13 07:2x UTC; orch's OK required before queueing): cell-ratio candidates C1 / C2 through
# the full gates, the face statistic judging both (Aniruddh's decision). Untimed. Build: main (results/a036.bundle), ctest first.
# Two lanes of 4 P-cores (np 4: np 3 cannot split 40x50x40 for the multigrid, Nx % px and Nz % pz must be 0; amendment before any run).
#   Lane A (cores 0-3): C1 base 40x50x48 (395), C1 refined 60x76x72 (395), C1 590 hold-out 60x76x72 (grid_policy --re 590 --nz395 48)
#   Lane B (cores 4-7): C2 base 40x50x40 (395), C2 refined 60x76x60 (395), C2 590 hold-out 60x76x60 (grid_policy --re 590 --nz395 40)
# Each run: from laminar, spin-up chunks until t >= 5000 (395) / 3000 (590) time units (the discard, exact), then one window run from that
# restart with statistics from its first step every 7 steps: 3200 time units at 395 (>= 25 eddy turnovers at u_tau 0.0079),
# 2000 at 590 (>= 25 at u_tau 0.0126). cfl 1, the v4/v6 acc keys (mg, 2 fixed V(2,1) cycles, mixed), run.dims auto.
O=$HOME/bespoke-solvers/results/a036
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
mkdir -p $O
git fetch -q -f results/a036.bundle main:refs/bundles/a036 2>&1 | tail -n 1
[ -d results/wt-a036 ] || git worktree add -q --detach results/wt-a036 refs/bundles/a036
git -C results/wt-a036 checkout -q -f --detach refs/bundles/a036 && git -C results/wt-a036 log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-a036; B=$R/results/build-a036
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -n 30 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed" $O/ctest.log
MG="$W/solvers/channel395/tools/make_grid.py"
python3 $MG --nx 40 --ny 50 --nz 48 -o $O/grid-c1b.dat > /dev/null
python3 $MG --nx 60 --ny 76 --nz 72 -o $O/grid-c1r.dat > /dev/null
python3 $MG --nx 40 --ny 50 --nz 40 -o $O/grid-c2b.dat > /dev/null
python3 $MG --nx 60 --ny 76 --nz 60 -o $O/grid-c2r.dat > /dev/null
python3 $W/cases/channel395/grid_policy.py --re 590 --nz395 48 > $O/policy-c1.txt
python3 $W/cases/channel395/grid_policy.py --re 590 --nz395 40 > $O/policy-c2.txt
python3 $MG --nx 60 --ny 76 --nz 72 --ratio 10.7028 -o $O/grid-c1h.dat > /dev/null
python3 $MG --nx 60 --ny 76 --nz 60 --ratio 10.7028 -o $O/grid-c2h.dat > /dev/null
grep -q "60 x  76 x  72" $O/policy-c1.txt && grep -q "60 x  76 x  60" $O/policy-c2.txt && grep -q "ratio 10.7028" $O/policy-c1.txt && grep -q "ratio 10.7028" $O/policy-c2.txt \
  || { echo "grid_policy output differs from the pre-registration"; cat $O/policy-c*.txt; exit 1; }
md5sum $O/grid-*.dat > $O/in.md5
KEYS="--set time.cfl=1.0 --set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
H590="--set case.Ubulk=0.21907 --set case.re_tau_target=590"
mpi() { local pes=$1; shift; OMP_NUM_THREADS=1 mpirun -n 4 --map-by pe-list=$pes:ordered $B/channel395 "$@"; }
# go tag pes tmin s1 units args...: spin-up from laminar in chunks (s1, then 2000 steps) until t >= tmin, then the window run
go() { local tag=$1 pes=$2 tmin=$3 s1=$4 units=$5; shift 5
  local prev=laminar k=0 d t n
  echo "-- $tag start $(date -u +%T)"
  while :; do
    k=$((k + 1)); d=$O/$tag-spin$k; n=2000; [ $k = 1 ] && n=$s1
    mpi $pes "$@" -init $prev -steps $n -stats 1000000000 -log 1000 -save 1000000000 -out $d > $d.stdout 2>&1 || { echo "-- $tag spin $k rc=$?"; return 1; }
    t=$(cut -d' ' -f1 $d/restart.txt); prev=restart:$d/restart.bin
    awk -v t=$t -v m=$tmin 'BEGIN { exit !(t >= m) }' && break
    [ $k -ge 30 ] && { echo "-- $tag spin did not reach $tmin"; return 1; }
  done
  local dtl=$(cut -d' ' -f3 $d/restart.txt); n=$(awk -v u=$units -v dt=$dtl 'BEGIN { printf "%d", u / dt + 1 }')
  echo "-- $tag spin: $k chunks, restart $(cat $d/restart.txt); window $n steps ($units units at dt $dtl) $(date -u +%T)"
  mpi $pes "$@" -init $prev -steps $n -stats 0 -every 7 -log 1000 -save $n -out $O/$tag > $O/$tag.stdout 2>&1
  echo "-- $tag rc=$? $(cat $O/$tag/restart.txt 2>/dev/null) end $(date -u +%T)"; grep -h "^# averaging" $O/$tag/profile.csv; }
laneA() {
  go C1-395b 0,1,2,3 5000 17000 3200 -grid $O/grid-c1b.dat $KEYS
  go C1-395r 0,1,2,3 5000 24000 3200 -grid $O/grid-c1r.dat $KEYS
  go C1-590 0,1,2,3 3000 23000 2000 -grid $O/grid-c1h.dat $KEYS $H590
}
laneB() {
  go C2-395b 4,5,6,7 5000 17000 3200 -grid $O/grid-c2b.dat $KEYS
  go C2-395r 4,5,6,7 5000 24000 3200 -grid $O/grid-c2r.dat $KEYS
  go C2-590 4,5,6,7 3000 23000 2000 -grid $O/grid-c2h.dat $KEYS $H590
}
echo "== runs start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
laneA > $O/laneA.txt 2>&1 &
laneB > $O/laneB.txt 2>&1 &
wait
cat $O/laneA.txt $O/laneB.txt
echo "end $(date -u +%FT%TZ)"

# A-042 accuracy check: the v7 confirmation recipe (a037-conf.inc, R2: run.noise 0.29) with poisson.reductions_fused=true, a rounding-level
# change to the flow-rate bulk; paired with R2 (a036-c1-confirmation-noise029), judged by the same gates (eval_a037.py). Untimed.
# Build: branch aniruddh/A-042-fused-reductions (c6def95) from results/a042.bundle; full ctest first.
# Usage (sourced by the job): conf_run <tag>   with tag C1-395b | C1-395r | C1-590
O=$HOME/bespoke-solvers/results/a042-acc
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
mkdir -p $O
git fetch -q -f results/a042.bundle aniruddh/A-042-fused-reductions:refs/bundles/a042 2>&1 | tail -n 1
[ -d results/wt-a042 ] || git worktree add -q --detach results/wt-a042 refs/bundles/a042
git -C results/wt-a042 checkout -q -f --detach refs/bundles/a042 && git -C results/wt-a042 log --oneline -1 | tee $O/commit.txt
[ "$(git -C results/wt-a042 rev-parse --short HEAD)" = c6def95 ] || { echo "wt-a042 is not at c6def95"; exit 1; }
W=$R/results/wt-a042; B=$R/results/build-a042
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -n 30 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed" $O/ctest.log
MG="$W/solvers/channel395/tools/make_grid.py"
python3 $MG --nx 40 --ny 50 --nz 48 -o $O/grid-c1b.dat > /dev/null
python3 $MG --nx 60 --ny 76 --nz 72 -o $O/grid-c1r.dat > /dev/null
python3 $W/cases/channel395/grid_policy.py --re 590 --nz395 48 > $O/policy-c1.txt
python3 $MG --nx 60 --ny 76 --nz 72 --ratio 10.7028 -o $O/grid-c1h.dat > /dev/null
grep -q "60 x  76 x  72" $O/policy-c1.txt && grep -q "ratio 10.7028" $O/policy-c1.txt || { echo "grid_policy output differs from the pre-registration"; cat $O/policy-c1.txt; exit 1; }
md5sum $O/grid-*.dat > $O/in.md5
KEYS="--set time.cfl=1.0 --set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.reductions_fused=true --set poisson.mg_precision=mixed"
NOISE="--set run.noise=0.29"
H590="--set case.Ubulk=0.21907 --set case.re_tau_target=590"
mpi() { local pes=$1; shift; OMP_NUM_THREADS=1 mpirun -n 4 --map-by pe-list=$pes:ordered $B/channel395 "$@"; }
# go tag pes tmin s1 units args...: job 352's function, unchanged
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
conf_run() {
  echo "== $1 start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
  case $1 in
    C1-395b) go C1-395b 0,1,2,3 5000 17000 3200 -grid $O/grid-c1b.dat $KEYS $NOISE ;;
    C1-395r) go C1-395r 0,1,2,3 5000 24000 3200 -grid $O/grid-c1r.dat $KEYS $NOISE ;;
    C1-590)  go C1-590 0,1,2,3 3000 23000 2000 -grid $O/grid-c1h.dat $KEYS $H590 $NOISE ;;
    *) echo "unknown tag $1"; return 2 ;;
  esac
  python3 -c "import json,sys; print(\"run.noise:\", json.load(open(sys.argv[1]))[\"config\"][\"run\"][\"noise\"])" $O/$1/run.json
  echo "end $(date -u +%FT%TZ)"
}

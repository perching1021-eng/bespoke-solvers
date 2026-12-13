# O-020 / scorecard v8 CANDIDATE = D1 (60x50x48) with momentum.reciprocal on (Aniruddh via orch 17:19 UTC; replaces the D0 candidate):
# the CONFIRMATION realisation, ONE fresh draw: run.noise 0.34, drawn 17:24:46 UTC before any result (O-020's D1 selection runs: 0.30/0.29/0.31).
# The C1 confirmation recipe (a037-conf.inc, job 352's go()) unchanged except the meshes and the key: base 60x50x48, refined 90x76x72,
# 590 on 90x76x72 (grid_policy with BASE nx 60, ratio 10.7028), every run with --set momentum.reciprocal=true. Untimed, np 4 on P-cores 0-3.
# Build: results/v8d1.bundle branch aniruddh/v8-d1-preview d8b53e4 = main 505b3bc + A-049 (3ce2381, PR #151) cherry-picked: the tree the
# squash merge produces; the card checks merged main's solvers/ bench/ cases/ against it. -Werror, full ctest first.
# Usage (sourced by the job): conf_run <tag>   with tag D1-395b | D1-395r | D1-590
O=$HOME/bespoke-solvers/results/v8d1conf
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
mkdir -p $O
git fetch -q -f results/v8d1.bundle aniruddh/v8-d1-preview:refs/bundles/v8d1 2>&1 | tail -n 1
git fetch -q -f results/a049.bundle aniruddh/A-049-reciprocal-rhs:refs/bundles/a049 2>&1 | tail -n 1   # 3ce2381 for the tree check (jobs 421-423 stopped here: lab-2 lacked it)
[ -d results/wt-v8d1 ] || git worktree add -q --detach results/wt-v8d1 refs/bundles/v8d1
git -C results/wt-v8d1 checkout -q -f --detach refs/bundles/v8d1 && git -C results/wt-v8d1 log --oneline -1 | cut -c1-100 | tee $O/commit.txt
[ "$(git -C results/wt-v8d1 rev-parse --short=7 HEAD)" = d8b53e4 ] || { echo "wt-v8d1 is not at d8b53e4"; exit 1; }
git -C results/wt-v8d1 diff --quiet 3ce2381 HEAD -- solvers/ && echo "solvers/ tree equals 3ce2381 (A-049)" | tee -a $O/commit.txt || { echo "solvers/ differs from 3ce2381: stop"; exit 1; }
W=$R/results/wt-v8d1; B=$R/results/build-v8d1
if [ ! -x $B/channel395 ]; then
  cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -n 30 $O/build.log; exit 1; }
  echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed" $O/ctest.log
fi
MG="$W/solvers/channel395/tools/make_grid.py"
python3 $MG --nx 60 --ny 50 --nz 48 -o $O/grid-d1b.dat > /dev/null
python3 $MG --nx 90 --ny 76 --nz 72 -o $O/grid-d1r.dat > /dev/null
python3 -c "import sys; sys.path.insert(0, '$W/cases/channel395'); import grid_policy as g; g.BASE['nx'] = 60; p = g.policy(590, 48); print(g.show(p))" > $O/policy-d1.txt
python3 $MG --nx 90 --ny 76 --nz 72 --ratio 10.7028 -o $O/grid-d1h.dat > /dev/null
grep -q "90 x  76 x  72" $O/policy-d1.txt || { echo "grid_policy (BASE nx 60) output differs from the pre-registration"; cat $O/policy-d1.txt; exit 1; }
cat $O/policy-d1.txt
md5sum $O/grid-*.dat > $O/in.md5
KEYS="--set time.cfl=1.0 --set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set momentum.reciprocal=true"
NOISE="--set run.noise=0.34"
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
    D1-395b) go D1-395b 0,1,2,3 5000 24000 3200 -grid $O/grid-d1b.dat $KEYS $NOISE ;;
    D1-395r) go D1-395r 0,1,2,3 5000 36000 3200 -grid $O/grid-d1r.dat $KEYS $NOISE ;;
    D1-590)  go D1-590 0,1,2,3 3000 34000 2000 -grid $O/grid-d1h.dat $KEYS $H590 $NOISE ;;
    *) echo "unknown tag $1"; return 2 ;;
  esac
  python3 -c "import json,sys; c=json.load(open(sys.argv[1]))['config']; print('run.noise:', c.get('run.noise'), '| momentum.reciprocal:', c.get('momentum.reciprocal'), '| case.re_tau_target:', c.get('case.re_tau_target'))" $O/$1/run.json
  echo "end $(date -u +%FT%TZ)"
}

# A-063 (batch C, external re-audit) re-gate: the v9 confirmation procedure (v9conf.inc, jobs 488-490) unchanged -- same keys, same
# noise draw (run.noise 0.32), same grids, spin-ups and windows -- on the batch C build (C1a per-cell Courant number, C1b diffusion
# limit, C3 face v_rms interpolation), so the fixes are the only change. Untimed, np 4 on cores 0-3. Usage: conf_run <tag>
# with tag D1-395b | D1-395r | D1-590. Set C (the branch commit, 8 hex) in the job before sourcing.
O=$HOME/bespoke-solvers/results/a063conf2   # fresh dir: a063conf holds job 530s stopped partial spin-up (not used)
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh   # as v9conf (the v9 builds used it)
set -u
mkdir -p $O
git fetch -q -f results/a063.bundle aniruddh/A-063-batch-c-numerics:refs/bundles/a063g 2>&1 | tail -n 1
[ -d results/wt-a063g ] || git worktree add -q --detach results/wt-a063g refs/bundles/a063g
git -C results/wt-a063g checkout -q -f --detach $C && git -C results/wt-a063g log --oneline -1 | cut -c1-100 | tee $O/commit.txt
[ "$(git -C results/wt-a063g rev-parse --short=8 HEAD)" = "$C" ] || { echo "wt-a063g is not at $C"; exit 1; }
W=$R/results/wt-a063g; B=$R/results/build-a063g-$C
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
KEYS="--set time.cfl=1.0 --set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set momentum.reciprocal=true --set projection.reciprocal=true --set momentum.tendency_fp32=true --set momentum.fused_stage=true"
NOISE="--set run.noise=0.32"
H590="--set case.Ubulk=0.21907 --set case.re_tau_target=590"
mpi() { local pes=$1; shift; OMP_NUM_THREADS=1 mpirun -n 4 --map-by pe-list=$pes:ordered $B/channel395 "$@"; }
# go tag pes tmin s1 units args...: job 352's function, with one fix: restart.txt has had more lines since #170 (A-056: 'format ...',
# 'fields ...'), so its time and dt are read from line 1 (jobs 483/484 failed in spin-up on this, no window ran; re-queued as 488-490)
go() { local tag=$1 pes=$2 tmin=$3 s1=$4 units=$5; shift 5
  local prev=laminar k=0 d t n
  echo "-- $tag start $(date -u +%T)"
  while :; do
    k=$((k + 1)); d=$O/$tag-spin$k; n=2000; [ $k = 1 ] && n=$s1
    mpi $pes "$@" -init $prev -steps $n -stats 1000000000 -log 1000 -save 1000000000 -out $d > $d.stdout 2>&1 || { echo "-- $tag spin $k rc=$?"; return 1; }
    t=$(head -n 1 $d/restart.txt | cut -d' ' -f1); prev=restart:$d/restart.bin
    awk -v t=$t -v m=$tmin 'BEGIN { exit !(t >= m) }' && break
    [ $k -ge 30 ] && { echo "-- $tag spin did not reach $tmin"; return 1; }
  done
  local dtl=$(head -n 1 $d/restart.txt | cut -d' ' -f3); n=$(awk -v u=$units -v dt=$dtl 'BEGIN { printf "%d", u / dt + 1 }')
  echo "-- $tag spin: $k chunks, restart $(head -n 1 $d/restart.txt); window $n steps ($units units at dt $dtl) $(date -u +%T)"
  mpi $pes "$@" -init $prev -steps $n -stats 0 -every 7 -log 1000 -save $n -out $O/$tag > $O/$tag.stdout 2>&1
  echo "-- $tag rc=$? $(head -n 1 $O/$tag/restart.txt 2>/dev/null) end $(date -u +%T)"; grep -h "^# averaging" $O/$tag/profile.csv; }
conf_run() {
  echo "== $1 start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
  case $1 in
    D1-395b) go D1-395b 0,1,2,3 5000 24000 3200 -grid $O/grid-d1b.dat $KEYS $NOISE ;;
    D1-395r) go D1-395r 0,1,2,3 5000 36000 3200 -grid $O/grid-d1r.dat $KEYS $NOISE ;;
    D1-590)  go D1-590 0,1,2,3 3000 34000 2000 -grid $O/grid-d1h.dat $KEYS $H590 $NOISE ;;
    *) echo "unknown tag $1"; return 2 ;;
  esac
  python3 -c "import json,sys; c=json.load(open(sys.argv[1]))['config']; print(' | '.join(k + ': ' + str(c.get(k)) for k in ('run.noise', 'momentum.reciprocal', 'projection.reciprocal', 'momentum.tendency_fp32', 'momentum.fused_stage', 'poisson.mg_e1_fp32', 'poisson.mg_fp64_shift', 'case.re_tau_target')))" $O/$1/run.json
  grep -h -i -m2 "multigrid\|levels\|FP64" $O/$1/log.txt 2>/dev/null | cut -c1-200
  echo "end $(date -u +%FT%TZ)"
}

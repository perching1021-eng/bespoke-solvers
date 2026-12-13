# C1 robustness (A-036/v7, for orch's decision on B.3b(a) u'+): extra independent C1 realisations on main d5b3e50 (the v7 recipe,
# a037-conf.inc / R2's keys, untimed), base C1-395b and refined C1-395r only (B.1 and B.3b; the hold-out is not in question).
# Realisations differ by run.noise (R1 0.30 selection, R2 0.29 confirmation, R3 = R2 + A-042 rounding): set C1NOISE and C1OUT before sourcing.
# Usage (sourced by the job): conf_run <tag>   with tag C1-395b | C1-395r
O=$HOME/bespoke-solvers/results/$C1OUT
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
mkdir -p $O
git fetch -q -f results/v10.bundle refs/remotes/origin/main:refs/bundles/c1main 2>&1 | tail -n 1
[ -d results/wt-c1main ] || git worktree add -q --detach results/wt-c1main refs/bundles/c1main
git -C results/wt-c1main checkout -q -f --detach refs/bundles/c1main && git -C results/wt-c1main log --oneline -1 | tee $O/commit.txt
case "$(git -C results/wt-c1main rev-parse HEAD)" in d5b3e50*) ;; *) echo "wt-c1main is not at d5b3e50"; exit 1 ;; esac
W=$R/results/wt-c1main; B=$R/results/build-c1main
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -n 30 $O/build.log; exit 1; }
MG="$W/solvers/channel395/tools/make_grid.py"
python3 $MG --nx 40 --ny 50 --nz 48 -o $O/grid-c1b.dat > /dev/null
python3 $MG --nx 60 --ny 76 --nz 72 -o $O/grid-c1r.dat > /dev/null
md5sum $O/grid-*.dat > $O/in.md5
KEYS="--set time.cfl=1.0 --set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
NOISE="--set run.noise=$C1NOISE"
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
    *) echo "unknown tag $1"; return 2 ;;
  esac
  python3 -c "import json,sys; c=json.load(open(sys.argv[1]))['config']; print('run.noise:', c.get('run.noise'), '| reductions_fused:', c.get('poisson.reductions_fused'))" $O/$1/run.json
  echo "end $(date -u +%FT%TZ)"
}

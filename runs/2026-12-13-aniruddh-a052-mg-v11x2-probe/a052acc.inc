# A-052 accuracy (pre-registered in task A-052: A-044's rule, 3 realisations): C1 base 40x50x48 with momentum.reciprocal,
# projection.reciprocal, momentum.tendency_fp32, momentum.fused_stage AND poisson.mg_pre=1 (V(1,1)x2) on branch c80c439, the v7 recipe (R2's
# keys and go(), unchanged, CFL 1.0, untimed). Realisations differ by run.noise (0.30 d1, 0.29 lab-2, 0.31 lab-4): set C1NOISE and C1OUT.
O=$HOME/bespoke-solvers/results/$C1OUT
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
mkdir -p $O
git fetch -q -f results/a051.bundle aniruddh/A-051-fused-rk-stage:refs/bundles/a051acc 2>&1 | tail -n 1
[ -d results/wt-a051acc ] || git worktree add -q --detach results/wt-a051acc refs/bundles/a051acc
git -C results/wt-a051acc checkout -q -f --detach refs/bundles/a051acc && git -C results/wt-a051acc log --oneline -1 | tee $O/commit.txt
case "$(git -C results/wt-a051acc rev-parse HEAD)" in c80c439*) ;; *) echo "wt-a051acc is not at c80c439"; exit 1 ;; esac
W=$R/results/wt-a051acc; B=$R/results/build-a051acc
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -n 30 $O/build.log; exit 1; }
MG="$W/solvers/channel395/tools/make_grid.py"
python3 $MG --nx 40 --ny 50 --nz 48 -o $O/grid-c1b.dat > /dev/null
md5sum $O/grid-*.dat > $O/in.md5
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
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
    C1-395b-tf11) go C1-395b-tf11 0,1,2,3 5000 17000 3200 -grid $O/grid-c1b.dat --set time.cfl=1.0 --set momentum.reciprocal=true --set projection.reciprocal=true --set momentum.tendency_fp32=true --set momentum.fused_stage=true --set poisson.mg_pre=1 $KEYS $NOISE ;;
    *) echo "unknown tag $1"; return 2 ;;
  esac
  python3 -c "import json,sys; c=json.load(open(sys.argv[1]))['config']; print('run.noise:', c.get('run.noise'), '| time.cfl:', c.get('time.cfl'), '| momentum.reciprocal:', c.get('momentum.reciprocal'), '| projection.reciprocal:', c.get('projection.reciprocal'), '| momentum.tendency_fp32:', c.get('momentum.tendency_fp32'), '| momentum.fused_stage:', c.get('momentum.fused_stage'), '| poisson.mg_pre:', c.get('poisson.mg_pre'))" $O/$1/run.json
  echo "end $(date -u +%FT%TZ)"
}

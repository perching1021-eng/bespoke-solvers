#!/usr/bin/env bash
# A-038 follow-up (0a2713f: node ids gathered to world rank 0, not all-gathered) vs main d5b3e50: full ctest (warnings as errors), then
# the "node placement:" log line and restart.bin on virtual nodes must be the same as main's: np 8 node_size 4 and np 6 node_size 2
# (multigrid, 12 steps), and np 8 with node_blocks off. d1.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a038g-check-d1; mkdir -p $O; : > $O/commit.txt
git fetch -q -f results/a038g.bundle aniruddh/A-038-node-gather:refs/bundles/a038g refs/remotes/origin/main:refs/bundles/main 2>&1 | tail -n 1
for v in a038g:0a2713f main:d5b3e50; do IFS=: read -r n c <<< "$v"
  [ -d results/wt-$n ] || git worktree add -q --detach results/wt-$n refs/bundles/$n
  git -C results/wt-$n checkout -q -f --detach refs/bundles/$n && git -C results/wt-$n log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
  case "$(git -C results/wt-$n rev-parse HEAD)" in $c*) ;; *) echo "wt-$n is not at $c"; exit 1 ;; esac
  cmake -S results/wt-$n/solvers/channel395 -B results/build-$n-g -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build-$n.log 2>&1 \
    && cmake --build results/build-$n-g -j 16 >> $O/build-$n.log 2>&1 || { echo "build $n failed"; tail -n 20 $O/build-$n.log; exit 1; }
done
echo "== ctest a038g $(date -u +%FT%TZ)"; ctest --test-dir results/build-a038g-g --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"
grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log
G=$O/grid.dat; python3 results/wt-main/solvers/channel395/tools/make_grid.py --nx 48 --ny 50 --nz 48 --lx 4 --lz 2 -o $G > /dev/null
for c in 8:4:true 6:2:true 8:4:false; do IFS=: read -r np ns bl <<< "$c"
  for b in main a038g; do
    o=$O/run-$b-np$np-ns$ns-$bl; mkdir -p $o
    OMP_NUM_THREADS=1 mpirun -n $np --map-by :OVERSUBSCRIBE results/build-$b-g/channel395 -grid $G -init laminar -steps 12 -save 12 -stats 1000 -log 12 \
      -out $o --set poisson.solver=mg --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set run.dims=1,0 --set run.px=2 \
      --set run.node_size=$ns --set run.node_blocks=$bl > $o.stdout 2>&1 || echo "run $b np$np rc=$?"
  done
  a=$(grep -ho "node placement: .*" $O/run-main-np$np-ns$ns-$bl.stdout | head -n 1); b=$(grep -ho "node placement: .*" $O/run-a038g-np$np-ns$ns-$bl.stdout | head -n 1)
  cmp -s $O/run-main-np$np-ns$ns-$bl/restart.bin $O/run-a038g-np$np-ns$ns-$bl/restart.bin && r=IDENTICAL || r=DIFFERS
  [ "$a" = "$b" ] && l=SAME || l=DIFFERENT
  echo "np $np node_size $ns blocks $bl: log line $l, restart.bin $r"
  echo "  main : ${a#node placement: }"; echo "  a038g: ${b#node placement: }"
  python3 -c "import json,sys; [print('  ', p.split('/')[-1], {k:v for k,v in json.load(open(p+'/run.json'))['results'].items() if k.startswith('node')}) for p in sys.argv[1:]]" $O/run-main-np$np-ns$ns-$bl $O/run-a038g-np$np-ns$ns-$bl
done
echo "end $(date -u +%FT%TZ)"

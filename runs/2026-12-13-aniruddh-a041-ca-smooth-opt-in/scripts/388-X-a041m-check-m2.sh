#!/usr/bin/env bash
# A-041 after merging main (A-042 #140, #141): tip 379ab95. Full ctest (warnings as errors), then restart.bin mg_ca_smooth on vs off
# (40 steps, v7 keys): stock np 4 and x16 np 8, each with reductions_fused false and true (A-041 must stay bitwise with A-042 on).
# Also the A-041 tip with ca off vs main 13047de (the default path must be main's). lab-2.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a041m-check-m2; mkdir -p $O; : > $O/commit.txt
git fetch -q -f results/a041m.bundle aniruddh/A-041-ca-smooth:refs/bundles/a041m refs/remotes/origin/main:refs/bundles/main 2>&1 | tail -n 1
for v in a041m:379ab95 main:13047de; do IFS=: read -r n c <<< "$v"
  [ -d results/wt-$n ] || git worktree add -q --detach results/wt-$n refs/bundles/$n
  git -C results/wt-$n checkout -q -f --detach refs/bundles/$n && git -C results/wt-$n log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
  case "$(git -C results/wt-$n rev-parse HEAD)" in $c*) ;; *) echo "wt-$n is not at $c"; exit 1 ;; esac
  cmake -S results/wt-$n/solvers/channel395 -B results/build-$n-c -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build-$n.log 2>&1 \
    && cmake --build results/build-$n-c -j 16 >> $O/build-$n.log 2>&1 || { echo "build $n failed"; tail -n 20 $O/build-$n.log; exit 1; }
done
echo "== ctest a041m $(date -u +%FT%TZ)"; ctest --test-dir results/build-a041m-c --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"
grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
W=$R/results/wt-main
python3 $W/solvers/channel395/tools/make_grid.py --nx 40 --ny 50 --nz 48 --lx 4 --lz 2 -o $O/grid-stock.dat > /dev/null
python3 $W/solvers/channel395/tools/make_grid.py --nx 160 --ny 50 --nz 192 --lx 16 --lz 8 -o $O/grid-x16.dat > /dev/null
one() { local b=$1 tag=$2 np=$3 grid=$4 extra=$5 out=$O/run-$1-$2
  OMP_NUM_THREADS=1 mpirun -n $np --bind-to core --map-by core $R/results/build-$b-c/channel395 -grid $grid -init laminar --set time.cfl=1.0 \
    --set run.dims=auto $KEYS $extra -steps 40 -warmup 5 -stats 1000000000 -log 1000000000 -save 40 -out $out > $out.stdout 2>&1 || echo "run $b $tag rc=$?"; }
cmpr() { cmp -s $1/restart.bin $2/restart.bin && echo IDENTICAL || echo DIFFERS; }
for s in stock:4 x16:8; do IFS=: read -r g np <<< "$s"
  one main $g $np $O/grid-$g.dat ""
  for rf in false true; do
    one a041m $g-rf$rf-ca0 $np $O/grid-$g.dat "--set poisson.reductions_fused=$rf --set poisson.mg_ca_smooth=false"
    one a041m $g-rf$rf-ca1 $np $O/grid-$g.dat "--set poisson.reductions_fused=$rf --set poisson.mg_ca_smooth=true"
    echo "$g np $np reductions_fused $rf: ca on vs off: restart.bin $(cmpr $O/run-a041m-$g-rf$rf-ca1 $O/run-a041m-$g-rf$rf-ca0)"
  done
  echo "$g np $np: PR default (ca off, rf off) vs main: restart.bin $(cmpr $O/run-a041m-$g-rffalse-ca0 $O/run-main-$g)"
done
echo "end $(date -u +%FT%TZ)"

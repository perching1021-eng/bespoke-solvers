#!/usr/bin/env bash
# O-018 (Aniruddh's decision 2026-12-14 via orch): momentum.reciprocal on by default, branch aniruddh/O-018-recip-default 6b815c01 on
# main 02dc72a6. Untimed checks on lab-4 (after job 479): build -Werror (branch + main), full ctest (branch), and bitwise restart.bin
# after 40 steps from laminar: (a) branch default vs main + momentum.reciprocal=true, (b) branch + momentum.reciprocal=false vs main
# default. stock 40x50x48 np 1 and 4, x16 160x50x192 np 4; v7 keys; and the fused path (fu) and FP32 tendencies (tffu) at x16 np 4.
# Expected: IDENTICAL everywhere (the change is only the default of an existing key).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/recip-default-m4; mkdir -p $O; : > $O/commit.txt
git fetch -q -f results/recip.bundle aniruddh/O-018-recip-default:refs/bundles/recip refs/remotes/origin/main:refs/bundles/main02 2>&1 | tail -n 1
for v in recip:refs/bundles/recip:6b815c01 main02:refs/bundles/main02:02dc72a6; do IFS=: read -r n ref c <<< "$v"
  [ -d results/wt-$n ] || git worktree add -q --detach results/wt-$n $ref
  git -C results/wt-$n checkout -q -f --detach $ref && git -C results/wt-$n log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
  case "$(git -C results/wt-$n rev-parse HEAD)" in $c*) ;; *) echo "wt-$n is not at $c"; exit 1 ;; esac
  cmake -S results/wt-$n/solvers/channel395 -B results/build-$n-c -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build-$n.log 2>&1 \
    && cmake --build results/build-$n-c -j 16 >> $O/build-$n.log 2>&1 || { echo "build $n failed"; tail -n 20 $O/build-$n.log; exit 1; }
done
echo "== ctest recip $(date -u +%FT%TZ)"; ctest --test-dir results/build-recip-c --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"
grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log
V7="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set time.cfl=1.0"
ON="--set momentum.reciprocal=true"; OFF="--set momentum.reciprocal=false"; FU="--set momentum.fused_stage=true"; TF="--set momentum.tendency_fp32=true"
MG=results/wt-main02/solvers/channel395/tools/make_grid.py
python3 $MG --nx 40 --ny 50 --nz 48 -o $O/grid-stock.dat > /dev/null
python3 $MG --nx 160 --ny 50 --nz 192 --lx 16 --lz 8 -o $O/grid-x16.dat > /dev/null
md5sum $O/grid-*.dat > $O/grids.md5
bit() { local b=$1 tag=$2 np=$3 grid=$4; shift 4; local out=$O/run-$b-$tag
  OMP_NUM_THREADS=1 mpirun -n $np --map-by core --bind-to core $R/results/build-$b-c/channel395 -grid $grid -init laminar $V7 "$@" \
    -steps 40 -warmup 5 -stats 1000000000 -log 1000000000 -save 40 -out $out > $out.stdout 2>&1 || echo "run $b $tag rc=$?"; }
same() { cmp -s $O/run-$1/restart.bin $O/run-$2/restart.bin && echo IDENTICAL || echo DIFFERS; }
echo "== bitwise $(date -u +%FT%TZ)"
NI=0; ND=0
for c in "stock:1:" "stock:4:" "x16:4:" "x16:4:fu" "x16:4:tffu"; do IFS=: read -r m np k <<< "$c"
  x=""; case $k in fu) x="$FU";; tffu) x="$TF $FU";; esac; t=$m-$np-${k:-def}
  bit recip $t-dflt $np $O/grid-$m.dat $x; bit main02 $t-on $np $O/grid-$m.dat $ON $x
  bit recip $t-off $np $O/grid-$m.dat $OFF $x; bit main02 $t-dflt $np $O/grid-$m.dat $x
  r1=$(same recip-$t-dflt main02-$t-on); r2=$(same recip-$t-off main02-$t-dflt)
  echo "$m np $np ${k:-default path}: branch default vs main+reciprocal $r1; branch+reciprocal=false vs main default $r2"
  for r in $r1 $r2; do [ $r = IDENTICAL ] && NI=$((NI+1)) || ND=$((ND+1)); done
done
echo "BITWISE SUMMARY: IDENTICAL $NI, DIFFERS $ND (of 10)"
grep -h "reciprocals instead" $O/run-recip-stock-1-def-dflt.stdout | head -n 1 | cut -c1-120
python3 -c "import json,sys; print('info.momentum_reciprocal branch default:', json.load(open(sys.argv[1])).get('info', {}).get('momentum_reciprocal'), '| branch off:', json.load(open(sys.argv[2])).get('info', {}).get('momentum_reciprocal'))" $O/run-recip-stock-1-def-dflt/run.json $O/run-recip-stock-1-def-off/run.json
echo "end $(date -u +%FT%TZ)"

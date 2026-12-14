#!/usr/bin/env bash
# A-057 item 1 diagnosis on lab-2 (untimed). Lab-4 job 476 found a057 (29b0d365) vs main (e3eb59a8) restart.bin DIFFERS on every
# fused-path pair, with real value differences (stock np 1 fu: max |du| 1.5e-11 after 40 steps), not signed zeros. Question: is it only
# FMA contraction formed differently (as A-034 job 345, A-039 job 358)? Build both with -ffp-contract=off and with GCC's default (fast),
# run 40 steps from laminar on a few fused-path pairs, cmp restart.bin. IDENTICAL with off and DIFFERS with fast => contraction only.
# Then count the FMA instructions per function of channel_rhs.cpp.o in each build (where the formed FMAs differ).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a057-diag-m2; mkdir -p $O; : > $O/commit.txt
git fetch -q -f results/a057.bundle aniruddh/A-057-fused-dead-r:refs/bundles/a057 refs/remotes/origin/main:refs/bundles/main57 2>&1 | tail -n 1
for v in a057:refs/bundles/a057:29b0d365 main57:refs/bundles/main57:e3eb59a8; do IFS=: read -r n ref c <<< "$v"
  [ -d results/wt-$n ] || git worktree add -q --detach results/wt-$n $ref
  git -C results/wt-$n checkout -q -f --detach $ref && git -C results/wt-$n log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
  case "$(git -C results/wt-$n rev-parse HEAD)" in $c*) ;; *) echo "wt-$n is not at $c"; exit 1 ;; esac
  for fc in off fast; do B=results/build-$n-fc$fc
    cmake -S results/wt-$n/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS="-ffp-contract=$fc" > $O/build-$n-$fc.log 2>&1 \
      && cmake --build $B -j 16 --target channel395 >> $O/build-$n-$fc.log 2>&1 || { echo "build $n $fc failed"; tail -n 20 $O/build-$n-$fc.log; exit 1; }
  done
done
V7="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set time.cfl=1.0"
BOTH="--set momentum.reciprocal=true --set projection.reciprocal=true"; FU="--set momentum.fused_stage=true"; TF="--set momentum.tendency_fp32=true"
MG=results/wt-main57/solvers/channel395/tools/make_grid.py
python3 $MG --nx 40 --ny 50 --nz 48 -o $O/grid-stock.dat > /dev/null
python3 $MG --nx 160 --ny 50 --nz 192 --lx 16 --lz 8 -o $O/grid-x16.dat > /dev/null
bit() { local b=$1 tag=$2 np=$3 grid=$4; shift 4; local out=$O/run-$b-$tag
  OMP_NUM_THREADS=1 mpirun -n $np --map-by core --bind-to core $R/results/$b/channel395 -grid $grid -init laminar $V7 "$@" \
    -steps 40 -warmup 5 -stats 1000000000 -log 1000000000 -save 40 -out $out > $out.stdout 2>&1 || echo "run $b $tag rc=$?"; }
echo "== bitwise $(date -u +%FT%TZ)"
for fc in off fast; do
  for c in "stock:1:fu:$FU" "stock:4:fu:$FU" "stock:4:tffu:$BOTH $TF $FU" "x16:4:bfu:$BOTH $FU" "x16:4:tffu:$BOTH $TF $FU"; do
    IFS=: read -r m np k f <<< "$c"
    bit build-main57-fc$fc $m-$np-$k $np $O/grid-$m.dat $f; bit build-a057-fc$fc $m-$np-$k $np $O/grid-$m.dat $f
    A=$O/run-build-a057-fc$fc-$m-$np-$k/restart.bin; M=$O/run-build-main57-fc$fc-$m-$np-$k/restart.bin
    cmp -s $A $M && r=IDENTICAL || r="DIFFERS ($(python3 results/a057-diag-m2/cmpbin.py $A $M | cut -c1-200))"
    echo "fp-contract=$fc $m np $np $k: a057 vs main $r"
  done
done
echo "== FMA instructions per function in channel_rhs.cpp.o (fusedStage, rhsT)"
for fc in off fast; do for n in main57 a057; do
  ob=$(find results/build-$n-fc$fc -name 'channel_rhs.cpp.o' | head -n 1)
  objdump -d -C --no-show-raw-insn "$ob" | awk -v tag="$n fc$fc" '
    /^[0-9a-f]+ <.*>:$/ { if (name != "") print tag, fma, mul, name; name = $0; sub(/^[0-9a-f]+ </, "", name); sub(/>:$/, "", name); fma = 0; mul = 0; next }
    /vfn?m(add|sub)[0-9]+[ps]d/ { fma++ } /[ \t]vmul[ps]d/ { mul++ }
    END { if (name != "") print tag, fma, mul, name }' | grep -E "fusedStage|rhsT" | cut -c1-200
done; done
echo "end $(date -u +%FT%TZ)"

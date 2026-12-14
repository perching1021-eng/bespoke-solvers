#!/usr/bin/env bash
# A-057 item 1b (daef6f90 on 29b0d365 on main e3eb59a8), untimed checks on lab-2, pre-registered to orch 2026-12-14 03:51 UTC
# (results/a057/prereg-item1b.md): build -Werror (branch + main, GCC default contraction), full ctest (branch), bitwise restart.bin after
# 40 steps on the fused path (stock 40x50x48, x4 80x50x96, x16 160x50x192 at np 1, 2, 4; fu, bfu, tffu, vtffu: 36 pairs) and on the x16
# np 4 default (unfused) path; then FMA / mul counts per rhsT symbol of channel_rhs.cpp.o, branch vs main (structural, reported only).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a057b-check-m2; mkdir -p $O; : > $O/commit.txt
git fetch -q -f results/a057b.bundle aniruddh/A-057-fused-dead-r:refs/bundles/a057b 2>&1 | tail -n 1
for v in a057b:refs/bundles/a057b:daef6f90 main57:refs/bundles/main57:e3eb59a8; do IFS=: read -r n ref c <<< "$v"
  [ -d results/wt-$n ] || git worktree add -q --detach results/wt-$n $ref
  git -C results/wt-$n checkout -q -f --detach $ref && git -C results/wt-$n log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
  case "$(git -C results/wt-$n rev-parse HEAD)" in $c*) ;; *) echo "wt-$n is not at $c"; exit 1 ;; esac
  cmake -S results/wt-$n/solvers/channel395 -B results/build-$n-c -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build-$n.log 2>&1 \
    && cmake --build results/build-$n-c -j 16 >> $O/build-$n.log 2>&1 || { echo "build $n failed"; tail -n 20 $O/build-$n.log; exit 1; }
done
echo "== ctest a057b $(date -u +%FT%TZ)"; ctest --test-dir results/build-a057b-c --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"
grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log
V7="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set time.cfl=1.0"
BOTH="--set momentum.reciprocal=true --set projection.reciprocal=true"; FU="--set momentum.fused_stage=true"; TF="--set momentum.tendency_fp32=true"
MG=results/wt-main57/solvers/channel395/tools/make_grid.py
python3 $MG --nx 40 --ny 50 --nz 48 -o $O/grid-stock.dat > /dev/null
python3 $MG --nx 80 --ny 50 --nz 96 --lx 8 --lz 4 -o $O/grid-x4.dat > /dev/null
python3 $MG --nx 160 --ny 50 --nz 192 --lx 16 --lz 8 -o $O/grid-x16.dat > /dev/null
md5sum $O/grid-*.dat > $O/grids.md5
bit() { local b=$1 tag=$2 np=$3 grid=$4; shift 4; local out=$O/run-$b-$tag
  OMP_NUM_THREADS=1 mpirun -n $np --map-by core --bind-to core $R/results/build-$b-c/channel395 -grid $grid -init laminar $V7 "$@" \
    -steps 40 -warmup 5 -stats 1000000000 -log 1000000000 -save 40 -out $out > $out.stdout 2>&1 || echo "run $b $tag rc=$?"; }
same() { local A=$O/run-$1/restart.bin M=$O/run-$2/restart.bin
  if cmp -s $A $M; then echo IDENTICAL; else echo "DIFFERS ($(python3 $O/cmpbin.py $A $M | cut -c1-160))"; fi; }
echo "== bitwise $(date -u +%FT%TZ)"
NI=0; ND=0
for m in stock x4 x16; do for np in 1 2 4; do
  for vv in "fu:$FU" "bfu:$BOTH $FU" "tffu:$BOTH $TF $FU" "vtffu:$TF $FU"; do k=${vv%%:*}; f=${vv#*:}
    bit main57 $m-$np-$k $np $O/grid-$m.dat $f; bit a057b $m-$np-$k $np $O/grid-$m.dat $f
    r=$(same a057b-$m-$np-$k main57-$m-$np-$k); echo "$m np $np $k: a057b vs main restart.bin $r"
    case "$r" in IDENTICAL) NI=$((NI+1));; *) ND=$((ND+1));; esac; done; done; done
bit main57 x16-4-def 4 $O/grid-x16.dat; bit a057b x16-4-def 4 $O/grid-x16.dat
echo "x16 np 4 default (unfused) path: a057b vs main restart.bin $(same a057b-x16-4-def main57-x16-4-def)"
echo "BITWISE SUMMARY: fused-path pairs IDENTICAL $NI, DIFFERS $ND (of 36)"
grep -h "fused by k planes" $O/run-a057b-x16-4-tffu.stdout | head -n 1 | cut -c1-160
echo "== FMA / mul counts per rhsT symbol in channel_rhs.cpp.o (structural; reported only)"
for n in main57 a057b; do
  ob=$(find results/build-$n-c -name 'channel_rhs.cpp.o' | head -n 1)
  objdump -d -C --no-show-raw-insn "$ob" | awk '
    /^[0-9a-f]+ <.*>:$/ { if (name != "") print fma, mul, name; name = $0; sub(/^[0-9a-f]+ </, "", name); sub(/>:$/, "", name); fma = 0; mul = 0; next }
    /vfn?m(add|sub)[0-9]+[ps]d/ { fma++ } /[ \t]vmul[ps]d/ { mul++ }
    END { if (name != "") print fma, mul, name }' | sed 's/, bool)/)/g' > $O/syms-$n.txt
  grep -c . $O/syms-$n.txt | sed "s/^/$n symbols: /"
done
for n in main57 a057b; do grep "rhsT" $O/syms-$n.txt | awk '{print $1, $2}' | sort | tr '\n' ' ' | sed "s/^/$n rhsT (fma mul): /"; echo; done
cmp -s <(grep rhsT $O/syms-main57.txt | awk '{print $1, $2}' | sort) <(grep rhsT $O/syms-a057b.txt | awk '{print $1, $2}' | sort) \
  && echo "rhsT FMA/mul counts: SAME as main" || echo "rhsT FMA/mul counts: DIFFERENT from main"
echo "end $(date -u +%FT%TZ)"

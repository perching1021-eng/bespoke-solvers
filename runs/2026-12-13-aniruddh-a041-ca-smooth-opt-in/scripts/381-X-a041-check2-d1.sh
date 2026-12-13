#!/usr/bin/env bash
# A-041 (commit db7adf6): 2-deep multigrid ghosts, one exchange per smoothing sweep (poisson.mg_ca_smooth). Correctness and MPI counts, no Rerun of 380 (not bitwise: odd global counts; fixed by caLevel).
# timing. (1) native Release build, warnings as errors, full ctest; the m2 tests verbose (test 3i: bitwise in 16 modes, fewer exchanges).
# (2) whole solver, v7 keys, 40 steps from laminar, ca on vs off: restart.bin cmp on stock np 4 (1x1x4 auto, 2x1x2), x16 np 4 (auto),
# np 8 (2x1x4 auto, 4x1x2). (3) mpicount x16 np 8 (2x1x4, 4x1x2): per rank per step, ca on vs off (40-step minus 20-step runs).
# (4) generic x86-64 build (no FMA instructions): m2 tests and the restart.bin cmp. d1.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a041-check2-d1; mkdir -p $O
git fetch -q -f results/a041.bundle aniruddh/A-041-ca-smooth:refs/bundles/a041 2>&1 | tail -n 1
[ -d results/wt-a041 ] || git worktree add -q --detach results/wt-a041 refs/bundles/a041
git -C results/wt-a041 checkout -q -f --detach refs/bundles/a041 && git -C results/wt-a041 log --oneline -1 | cut -c1-100 | tee $O/commit.txt
[ "$(git -C results/wt-a041 rev-parse --short HEAD)" = db7adf6 ] || { echo "wt-a041 is not at db7adf6"; exit 1; }
W=$R/results/wt-a041
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
G=$O/grids; mkdir -p $G
for s in stock:1:1 x16:4:4; do IFS=: read -r n ax az <<< "$s"
  python3 $W/solvers/channel395/tools/make_grid.py --nx $((40 * ax)) --ny 50 --nz $((48 * az)) --lx $((4 * ax)) --lz $((2 * az)) -o $G/ours-$n.dat > /dev/null; done
make -s -C $W/bench/mpicount libmpicount.so > $O/mpicount-build.log 2>&1 || { echo "mpicount build failed"; tail -n 5 $O/mpicount-build.log; }
MPC=$W/bench/mpicount/libmpicount.so
one() { local B=$1 tag=$2 np=$3 grid=$4 px=$5 ca=$6 steps=${7:-40} pre=${8:-}
  local out=$O/$B-run-$tag-ca$ca-s$steps dims="--set run.dims=auto"
  [ "$px" != auto ] && dims="--set run.px=$px --set run.dims=1,0"
  env OMP_NUM_THREADS=1 mpirun -n $np --bind-to core --map-by core ${pre:+-x LD_PRELOAD=$pre -x MPICOUNT_DIR=$out} $BD/channel395 -grid $grid -init laminar \
    --set time.cfl=1.0 $dims $KEYS --set poisson.mg_ca_smooth=$ca -steps $steps -warmup 5 -stats 1000000000 -log 1000000000 \
    -save $([ -z "$pre" ] && echo $steps || echo 1000000000) -out $out > $out.stdout 2>&1 || echo "run $B $tag ca$ca s$steps rc=$?"; }
variant() { local B=$1 flags=$2
  BD=$R/results/build-a041-$B
  echo "== build $B ($flags) $(date -u +%FT%TZ)"
  cmake -S $W/solvers/channel395 -B $BD -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON $flags > $O/$B-build.log 2>&1 \
    && cmake --build $BD -j 16 >> $O/$B-build.log 2>&1 || { echo "build $B failed"; grep -m5 -B2 -A8 "error" $O/$B-build.log | head -n 40; return 1; }
  waitidle || { echo "machine not idle"; return 1; }
  if [ "$B" = native ]; then ctest --test-dir $BD --output-on-failure > $O/$B-ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed" $O/$B-ctest.log
    grep -hE "mg-ca-smooth|FAIL" $BD/Testing/Temporary/LastTest.log | cut -c1-200; fi
  ctest --test-dir $BD -R "m2" -V > $O/$B-ctest-m2.log 2>&1; echo "m2 rc=$?"
  grep -hE "A-041|A-039|FAIL" $O/$B-ctest-m2.log | sed 's/^[0-9]*: //' | cut -c1-230 | sort | uniq -c
  grep -h "info: A-041" $O/$B-ctest-m2.log | head -n 10
  for c in stock:4:auto stock:4:2 x16:4:auto x16:8:auto x16:8:4; do IFS=: read -r s np px <<< "$c"
    local tag=$s-n$np-px$px
    for ca in true false; do one $B $tag $np $G/ours-$s.dat $px $ca; done
    local a=$O/$B-run-$tag-catrue-s40 b=$O/$B-run-$tag-cafalse-s40
    if cmp -s $a/restart.bin $b/restart.bin; then r="restart.bin IDENTICAL"; else r="restart.bin DIFFERS"; fi
    echo "$B $s np $np px $px: $r | grid $(grep -ho 'process grid (multigrid): [0-9x ]*' $a.stdout | head -n 1 | cut -d: -f2) | halo exchanges/step $(grep -ho 'rank 0: [0-9.]* halo exchanges' $a.stdout | cut -d' ' -f3) vs $(grep -ho 'rank 0: [0-9.]* halo exchanges' $b.stdout | cut -d' ' -f3)"
  done
}
variant native "" || exit 1
echo "== mpicount $(date -u +%FT%TZ)"
for c in x16:8:auto x16:8:4; do IFS=: read -r s np px <<< "$c"; for ca in true false; do for st in 20 40; do one native mpc-$s-n$np-px$px $np $G/ours-$s.dat $px $ca $st $MPC; done; done; done
python3 - $O <<'ENDPY'
import json, sys
from pathlib import Path
O = Path(sys.argv[1])
def f(tag, ca, st):
    j = json.loads((O / f"native-run-{tag}-ca{ca}-s{st}" / "mpicount.json").read_text())
    return {n: (v["calls"]["mean"], v["bytes"]["mean"]) for n, v in j["functions"].items()}
for tag in ("mpc-x16-n8-pxauto", "mpc-x16-n8-px4"):
    per = {}
    for ca in ("true", "false"):
        a, b = f(tag, ca, 40), f(tag, ca, 20)
        per[ca] = {n: ((a[n][0] - b.get(n, (0, 0))[0]) / 20, (a[n][1] - b.get(n, (0, 0))[1]) / 20) for n in a}
    print(f"{tag}: per rank (mean) per step, ca_smooth true vs false")
    for n in sorted(set(per["true"]) | set(per["false"])):
        c1, b1 = per["true"].get(n, (0, 0)); c0, b0 = per["false"].get(n, (0, 0))
        if c1 or c0: print(f"  {n:10s} calls {c1:9.2f} vs {c0:9.2f} ({100 * (c1 - c0) / c0 if c0 else 0:+.1f} %)   bytes {b1:12.0f} vs {b0:12.0f} ({100 * (b1 - b0) / b0 if b0 else 0:+.1f} %)")
ENDPY
variant generic "-DCH395_NATIVE=OFF"
echo "end $(date -u +%FT%TZ)"

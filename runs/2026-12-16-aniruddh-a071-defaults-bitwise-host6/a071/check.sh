#!/usr/bin/env bash
# A-071 check job on host6, slot P (package 0 only; orch HUMAN DECISION 07:10 UTC 16 Dec: correctness, no quiet gate, never
# overlapping a timing run of ours). Build branch + main (-Werror, nice, 8 make jobs, package 0 by the runner's taskset), the
# branch's full ctest with every test launch mapped to package 0's cores 0-7, and restart.bin bit-identity on 60x50x48, 40 steps,
# np 1 and np 4:
#   proof  branch defaults (no keys)                 vs main + projection.reciprocal, momentum.tendency_fp32, momentum.fused_stage true
#   off    branch + the three keys false             vs main defaults (=false restores today's path)
#   v9     branch v9 keys                            vs main v9 keys
# Usage (queue job): TAG=a071 BR=aniruddh/A-071-v9-levers-default C=<sha> MAIN=<sha> bash results/a071/check.sh
R=$HOME/bespoke-solvers; cd $R || exit 1
set -u
: "${TAG:?}" "${BR:?}" "${C:?}" "${MAIN:?}"
O=$R/results/$TAG-check; mkdir -p $O; : > $O/commit.txt
echo "== start $(date -u +%FT%TZ) load $(cut -d' ' -f1-3 /proc/loadavg) slot ${QSLOT:-?} cpus ${QCPUS:-?}"
PKG0="--map-by pe-list=0,1,2,3,4,5,6,7:ordered"
# probe: where do 4 ranks land with the test flags? (:OVERSUBSCRIBE only as a safety for more ranks than listed PEs)
TFLAGS="$PKG0:OVERSUBSCRIBE"
if ! mpirun -n 4 $TFLAGS bash -c 'echo "rank $OMPI_COMM_WORLD_RANK cpus $(grep Cpus_allowed_list /proc/self/status | cut -f2)"' > $O/probe.txt 2>&1; then
  echo "probe with :OVERSUBSCRIBE failed; using the plain list"; cat $O/probe.txt | head -n 5; TFLAGS="$PKG0"
  mpirun -n 4 $TFLAGS bash -c 'echo "rank $OMPI_COMM_WORLD_RANK cpus $(grep Cpus_allowed_list /proc/self/status | cut -f2)"' > $O/probe.txt 2>&1 \
    || { echo "probe failed"; cat $O/probe.txt; exit 1; }
fi
sort $O/probe.txt; echo "test flags: $TFLAGS"
git fetch -q -f results/$TAG.bundle "refs/heads/$BR:refs/bundles/$TAG" "refs/remotes/origin/main:refs/bundles/main-$TAG" 2>&1 | tail -n 1
for v in $TAG:refs/bundles/$TAG:$C main-$TAG:refs/bundles/main-$TAG:$MAIN; do IFS=: read -r n ref c <<< "$v"
  [ -d results/wt-$n ] || git worktree add -q --detach results/wt-$n $ref
  git -C results/wt-$n checkout -q -f --detach $ref && git -C results/wt-$n clean -q -fd solvers
  case "$(git -C results/wt-$n rev-parse HEAD)" in $c*) ;; *) echo "wt-$n is not at $c"; exit 1 ;; esac
  git -C results/wt-$n log --oneline -1 | cut -c1-120 | sed "s/^/$n: /" | tee -a $O/commit.txt
  rm -rf results/build-$n
  nice cmake -S results/wt-$n/solvers/channel395 -B results/build-$n -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON \
      -DCH395_MPI_OVERSUBSCRIBE= "-DCH395_MPIEXEC_PREFLAGS=$TFLAGS" > $O/build-$n.log 2>&1 \
    && nice cmake --build results/build-$n -j 8 >> $O/build-$n.log 2>&1 || { echo "build $n failed"; grep -E 'error|Error' $O/build-$n.log | head -n 30; exit 1; }
  echo "build $n ok $(date -u +%T)"
done
echo "== ctest $TAG $(date -u +%FT%TZ)"
nice ctest --test-dir results/build-$TAG --output-on-failure > $O/ctest-$TAG.log 2>&1; echo "ctest $TAG rc=$?"
grep -E "tests passed|tests failed|\*\*\*Failed|Failed  " $O/ctest-$TAG.log | head -n 30
grep -hE "^(FAIL|PASS) .*golden|^FAIL" $O/ctest-$TAG.log results/build-$TAG/test-out/*/*.txt 2>/dev/null | sort -u | head -n 40
grep -hE "inviscid|laminar" $O/ctest-$TAG.log results/build-$TAG/test-out/*.txt results/build-$TAG/test-out/*/*.txt 2>/dev/null | grep -E "PASS|FAIL|energy|momentum" | sort -u | head -n 24
K3T="--set projection.reciprocal=true --set momentum.tendency_fp32=true --set momentum.fused_stage=true"
K3F="--set projection.reciprocal=false --set momentum.tendency_fp32=false --set momentum.fused_stage=false"
V9="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set time.cfl=1.0 --set momentum.reciprocal=true $K3T"
NODE="--set run.dims=auto --set run.grid_alpha_s=5e-7 --set run.grid_beta_s_per_byte=4.7e-10"
python3 results/wt-main-$TAG/solvers/channel395/tools/make_grid.py --nx 60 --ny 50 --nz 48 -o $O/grid-d1.dat > /dev/null
one() { local b=$1 tag=$2 np=$3; shift 3; local out=$O/run-$b-$tag-np$np; rm -rf $out
  OMP_NUM_THREADS=1 timeout 1800 nice mpirun -n $np $PKG0 $R/results/build-$b/channel395 -grid $O/grid-d1.dat -init laminar "$@" \
    -steps 40 -warmup 5 -stats 1000000000 -log 1000000000 -save 40 -out $out > $out.stdout 2>&1 || echo "run $b $tag np$np rc=$?"; }
echo "== bitwise $(date -u +%FT%TZ)"
for np in 1 4; do
  one $TAG proof $np;            one main-$TAG proof $np $K3T
  one $TAG off $np $K3F;         one main-$TAG off $np
  one $TAG v9 $np $V9 $NODE;     one main-$TAG v9 $np $V9 $NODE
done
for k in proof off v9; do for np in 1 4; do
  a=$O/run-$TAG-$k-np$np; m=$O/run-main-$TAG-$k-np$np
  r=$(cmp -s $a/restart.bin $m/restart.bin && echo IDENTICAL || echo DIFFERS)
  echo "restart.bin 60x50x48 40 steps $k np $np: branch vs main $r ($(stat -c %s $a/restart.bin 2>/dev/null) bytes)"
done; done
for k in proof off; do grep -h '^precision' $O/run-$TAG-$k-np4/restart.txt $O/run-main-$TAG-$k-np4/restart.txt | sed "s/^/$k: /"; done
python3 - $O $TAG <<'PY'
import json, sys
O, T = sys.argv[1], sys.argv[2]
for k in ("proof", "off"):
    for b in (T, f"main-{T}"):
        r = json.load(open(f"{O}/run-{b}-{k}-np4/run.json"))
        info = r.get("info", r.get("env", {}).get("info", {}))
        print(k, b, {x: info.get(x) for x in ("projection_reciprocal", "momentum_tendency_fp32", "momentum_fused_stage", "momentum_reciprocal")})
PY
grep -h "Momentum:\|Projection: recip" $O/run-$TAG-proof-np4.stdout | head -n 4
echo "== done $(date -u +%FT%TZ) load $(cut -d' ' -f1-3 /proc/loadavg)"

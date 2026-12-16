#!/usr/bin/env bash
#QUEUE after=019-P-a071-check2
# A-071: the check again on 9a52730f (the restart check compares precision keys with true/false as 1/0), then the restart warning
# in four continuations at np 4, 45 steps, on package 0
TAG=a071c BR=aniruddh/A-071-v9-levers-default C=9a52730f0c MAIN=f2e2835a95 bash results/a071/check.sh || exit $?
R=$HOME/bespoke-solvers; cd $R || exit 1
O=$R/results/a071c-check; PKG0="--map-by pe-list=0,1,2,3,4,5,6,7:ordered"
V9="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set time.cfl=1.0 --set momentum.reciprocal=true --set projection.reciprocal=true --set momentum.tendency_fp32=true --set momentum.fused_stage=true"
echo "== restart warning $(date -u +%FT%TZ)"
cont() { local bin=$1 from=$2 name=$3 want=$4; shift 4; local out=$O/cont-$name; rm -rf $out
  OMP_NUM_THREADS=1 timeout 600 nice mpirun -n 4 $PKG0 $R/results/$bin/channel395 -grid $O/grid-d1.dat -init "restart:$O/$from/restart.bin" "$@" \
    -steps 45 -warmup 0 -stats 1000000000 -log 1000000000 -save 1000000000 -out $out > $out.stdout 2>&1 || echo "cont $name rc=$?"
  local got; got=$(grep -q "not a bitwise continuation" $out.stdout && echo WARNS || echo "no warning")
  echo "cont $name ($bin, from $from): $got, expected $want $([ "$got" = "$want" ] && echo PASS || echo FAIL)"
  grep -h "precision keys" $out.stdout | head -n 1 | cut -c1-400; }
cont build-a071c  run-main-a071c-v9-np4    v9keys-to-defaults   "no warning"
cont build-a071c  run-a071c-proof-np4      defaults-to-v9keys   "no warning" $V9
cont build-a071c  run-a071c-off-np4        off-to-defaults      WARNS
cont build-a071b  run-main-a071c-v9-np4    v9keys-to-defaults-before-fix WARNS
echo "== done $(date -u +%FT%TZ) load $(cut -d' ' -f1-3 /proc/loadavg)"

#!/usr/bin/env bash
# PR #111 R1 identity + H1 restated with VVF (orch 06:38 UTC; #112 follow-up ii). Untimed, about 12 min.
# Build H = build-o019h (PR head 0d6d226, built by job 350), run with sgs.wale_simd=false so that every trajectory is job 348's exactly.
# Reruns R1-acc, R2-z2, R3-stock, R4-ctl of job 348 with identical arguments. Expect: restart.bin and profile*.csv data rows identical to
# job 348's (R1 also to v4 acc), profile_face*.csv columns y,U,uu,ww,uv,nut identical; only vv in profile_face*.csv changes (VVF).
O=$HOME/bespoke-solvers/results/o019vvf
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
mkdir -p $O
B=$R/results/build-o019h; P=$R/results/o019run; I=$R/results/o019/in
[ -x $B/channel395 ] || { echo "build-o019h missing (job 350 first)"; exit 1; }
git -C $R/results/wt-o019h log --oneline -1 | tee $O/commit.txt
md5sum $I/* $P/grid-40x50x60.dat $R/results/o016/in/restart.bin $R/results/o016/in/grid-60x76x90.dat > $O/in.md5 2>&1
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
go() { local tag=$1 pes=$2; shift 2
  echo "-- $tag start $(date -u +%T)"
  OMP_NUM_THREADS=1 mpirun -n 3 --map-by pe-list=$pes:ordered $B/channel395 "$@" --set sgs.wale_simd=false -log 250 -out $O/$tag > $O/$tag.stdout 2>&1
  echo "-- $tag rc=$? $(cat $O/$tag/restart.txt 2>/dev/null) end $(date -u +%T)"; }
laneA() {
  go R1-acc 5,6,7 -grid $R/results/o016/in/grid-60x76x90.dat --set time.cfl=1.0 --set run.dims=1,3 $KEYS \
    -init restart:$R/results/o016/in/restart.bin -steps 18923 -stats 1183 -every 12 -save 100000000
}
laneB() {
  go R2-z2 2,3,4 -grid $I/grid-z2.dat --set time.cfl=1.0 -init restart:$I/z2-s1/restart.bin -steps 11030 -stats 0 -every 7 -save 11030
  go R3-stock 2,3,4 -grid $R/results/build-o019/case/grid.dat --set time.cfl=1.0 -init restart:$I/stock-s1/restart.bin -steps 13540 -stats 3390 -every 7 -save 13540
  go R4-ctl 2,3,4 -grid $P/grid-40x50x60.dat --set time.cfl=1.0 -init laminar -steps 29600 -stats 18500 -every 7 -save 29600
}
echo "== runs start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
laneA > $O/laneA.txt 2>&1 &
laneB > $O/laneB.txt 2>&1 &
wait
cat $O/laneA.txt $O/laneB.txt
rows() { grep -v '^#' "$1"; }
for t in R1-acc R2-z2 R3-stock R4-ctl; do
  cmp -s $O/$t/restart.bin $P/$t/restart.bin && echo "IDENTICAL $t restart.bin vs job 348" || echo "DIFFERS $t restart.bin vs job 348"
  for f in profile.csv profile_h1.csv profile_h2.csv; do
    [ -e $P/$t/$f ] || continue
    cmp -s <(rows $O/$t/$f) <(rows $P/$t/$f) && echo "IDENTICAL $t $f rows" || echo "DIFFERS $t $f rows"; done
  for f in profile_face.csv profile_face_h1.csv profile_face_h2.csv; do
    [ -e $P/$t/$f ] || continue
    cmp -s <(rows $O/$t/$f | cut -d, -f1,2,3,5,6,7) <(rows $P/$t/$f | cut -d, -f1,2,3,5,6,7) && echo "IDENTICAL $t $f y,U,uu,ww,uv,nut" || echo "DIFFERS $t $f y,U,uu,ww,uv,nut"; done
done
V=$R/results/v4-m2/acc
cmp -s $O/R1-acc/restart.bin $V/restart.bin && echo "R1 restart.bin IDENTICAL to v4 acc" || echo "R1 restart.bin DIFFERS from v4 acc"
cmp -s <(rows $O/R1-acc/profile.csv) <(rows $V/profile.csv) && echo "R1 profile.csv rows IDENTICAL to v4 acc" || echo "R1 profile.csv rows DIFFER from v4 acc"
echo "end $(date -u +%FT%TZ)"

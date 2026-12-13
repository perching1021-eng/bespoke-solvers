#!/usr/bin/env bash
# PR #111 identity check (orch 06:38 UTC: "self-merge on green CI, with the R1 identity still holding"). Untimed, about 5 min.
# Builds: H = PR head 0d6d226 (face statistic for u, v (VVF), w; main merged in), M = its main parent fc86af4 (A-034 in, wale_simd default true),
#         O = build-o019 (03e8e12; job 348 showed R1 restart.bin and profile.csv rows identical to v4 acc).
# Runs: stock 40x50x30 from the t017 stock-s1 restart, 3000 steps, stats from 0 every 7, np 3 (two lanes on separate P-cores).
#   C1: H default vs M default -> restart.bin, profile.csv/_h1/_h2 rows identical (the PR's diff leaves trajectory and centre statistic alone on main).
#   C2: H with sgs.wale_simd=false vs O -> restart.bin, profile.csv rows identical (the chain back to v4 acc), and profile_face.csv
#       columns U, uu, ww, uv, nut identical; vv differs by design (VVF replaces the centred vv in the face files).
O=$HOME/bespoke-solvers/results/o019b
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
mkdir -p $O
git fetch -q -f results/o019b.bundle aniruddh/O-019-face-variance:refs/bundles/o019b 2>&1 | tail -1
for t in h m; do
  c=refs/bundles/o019b; [ $t = m ] && c=refs/bundles/o019b^2
  [ -d results/wt-o019$t ] || git worktree add -q --detach results/wt-o019$t $c
  git -C results/wt-o019$t checkout -q -f --detach $c && echo "$t $(git -C results/wt-o019$t log --oneline -1)" | tee -a $O/commit.txt
  cmake -S results/wt-o019$t/solvers/channel395 -B results/build-o019$t -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build-$t.log 2>&1 \
    && cmake --build results/build-o019$t -j 16 >> $O/build-$t.log 2>&1 || { echo "build $t failed"; tail -n 30 $O/build-$t.log; exit 1; }
done
echo "== ctest H outputs+restart $(date -u +%FT%TZ)"; ctest --test-dir results/build-o019h -R "solver_outputs|solver_restart" --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"
grep -E "tests passed|tests failed|FAIL" $O/ctest.log | head -n 6
I=$R/results/o019/in; G=$R/results/build-o019/case/grid.dat
md5sum $I/stock-s1/restart.bin $G > $O/in.md5
go() { local tag=$1 bin=$2 pes=$3; shift 3
  OMP_NUM_THREADS=1 mpirun -n 3 --map-by pe-list=$pes:ordered $R/results/$bin/channel395 -grid $G --set time.cfl=1.0 \
    -init restart:$I/stock-s1/restart.bin -steps 3000 -stats 0 -every 7 -log 500 -save 3000 "$@" -out $O/$tag > $O/$tag.stdout 2>&1
  echo "-- $tag rc=$? $(cat $O/$tag/restart.txt 2>/dev/null)"; }
echo "== runs start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
{ go Hdef build-o019h 5,6,7; go Mdef build-o019m 5,6,7; } > $O/laneA.txt 2>&1 &
{ go Hoff build-o019h 2,3,4 --set sgs.wale_simd=false; go Oref build-o019 2,3,4; } > $O/laneB.txt 2>&1 &
wait
cat $O/laneA.txt $O/laneB.txt
same() { cmp -s "$1" "$2" && echo "IDENTICAL $3" || echo "DIFFERS $3 ($(cmp "$1" "$2" 2>&1 | head -n 1))"; }
rows() { grep -v '^#' "$1"; }
samerows() { cmp -s <(rows "$1") <(rows "$2") && echo "IDENTICAL $3 (data rows)" || echo "DIFFERS $3 (data rows)"; }
same $O/Hdef/restart.bin $O/Mdef/restart.bin "C1 restart.bin"
for f in profile.csv profile_h1.csv profile_h2.csv; do samerows $O/Hdef/$f $O/Mdef/$f "C1 $f"; done
same $O/Hoff/restart.bin $O/Oref/restart.bin "C2 restart.bin"
for f in profile.csv profile_h1.csv profile_h2.csv; do samerows $O/Hoff/$f $O/Oref/$f "C2 $f"; done
for f in profile_face.csv profile_face_h1.csv profile_face_h2.csv; do
  cmp -s <(rows $O/Hoff/$f | cut -d, -f1,2,3,5,6,7) <(rows $O/Oref/$f | cut -d, -f1,2,3,5,6,7) && echo "IDENTICAL C2 $f columns y,U,uu,ww,uv,nut" || echo "DIFFERS C2 $f columns y,U,uu,ww,uv,nut"
  cmp -s <(rows $O/Hoff/$f | cut -d, -f4) <(rows $O/Oref/$f | cut -d, -f4) && echo "SAME C2 $f vv (unexpected)" || echo "vv differs C2 $f (expected: VVF)"
done
grep -h "^# statistic" $O/Hoff/profile_face.csv $O/Oref/profile_face.csv
echo "end $(date -u +%FT%TZ)"

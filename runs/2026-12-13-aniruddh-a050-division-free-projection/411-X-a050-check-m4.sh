#!/usr/bin/env bash
# A-050 (185e83b, on A-049): build (warnings as errors), full ctest (test_m3 decomp precip), restart.bin of the branch default vs main 733b842
# (bitwise, stock np 4, v7 keys, 40 steps), then step time: default (d), momentum.reciprocal (r), both keys (b), order d r b b r d x 3,
# C1 base 40x50x48 np 4 (P-cores 0-3), 1505 steps + 5 warm-up. lab-4 (pre-registered in A-050).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a050-check-m4; mkdir -p $O; : > $O/commit.txt
git fetch -q -f results/a050.bundle aniruddh/A-050-reciprocal-projection:refs/bundles/a050c refs/remotes/origin/main:refs/bundles/main49 2>&1 | tail -n 1
for v in a050c:185e83b main49:733b842; do IFS=: read -r n c <<< "$v"; ref=refs/bundles/$n
  [ -d results/wt-$n ] || git worktree add -q --detach results/wt-$n $ref
  git -C results/wt-$n checkout -q -f --detach $ref && git -C results/wt-$n log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
  case "$(git -C results/wt-$n rev-parse HEAD)" in $c*) ;; *) echo "wt-$n is not at $c"; exit 1 ;; esac
  cmake -S results/wt-$n/solvers/channel395 -B results/build-$n-c -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build-$n.log 2>&1 \
    && cmake --build results/build-$n-c -j 16 >> $O/build-$n.log 2>&1 || { echo "build $n failed"; tail -n 20 $O/build-$n.log; exit 1; }
done
echo "== ctest a050 $(date -u +%FT%TZ)"; ctest --test-dir results/build-a050c-c --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"
grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log
grep -h "^PASS\|^FAIL" results/build-a050c-c/test-out/m*-dprc*.log 2>/dev/null | sort | uniq -c | cut -c1-160
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set time.cfl=1.0"
python3 results/wt-main49/solvers/channel395/tools/make_grid.py --nx 40 --ny 50 --nz 48 -o $O/grid-c1b.dat > /dev/null
one() { local b=$1 tag=$2 st=$3 extra=$4 out=$O/run-$1-$2
  OMP_NUM_THREADS=1 mpirun -n 4 --map-by pe-list=0,1,2,3:ordered $R/results/build-$b-c/channel395 -grid $O/grid-c1b.dat -init laminar $KEYS $extra \
    -steps $st -warmup 5 -stats 1000000000 -log 1000000000 -save $st -out $out > $out.stdout 2>&1 || echo "run $b $tag rc=$?"; }
one main49 def 40 ""; one a050c def 40 ""
echo "branch default vs main 733b842: restart.bin $(cmp -s $O/run-a050c-def/restart.bin $O/run-main49-def/restart.bin && echo IDENTICAL || echo DIFFERS)"
for r in 1 2 3; do for ps in def rcp both both rcp def; do x=""; [ $ps = rcp ] && x="--set momentum.reciprocal=true"; [ $ps = both ] && x="--set momentum.reciprocal=true --set projection.reciprocal=true"; one a050c t$r-$ps-$RANDOM 1505 "$x"; done; done
python3 - $O <<'PY'
import json, sys, statistics as st
from pathlib import Path
O = Path(sys.argv[1]); t = {"def": [], "rcp": [], "both": []}
for d in sorted(O.glob("run-a050c-t*")):
    if not (d / "run.json").exists(): continue
    j = json.load(open(d / "run.json")); ps = d.name.split("-")[3]; r = j["results"]; tm = j["timers"]
    f = r["time_per_step_s"] * 1e3 / tm["step"]["mean"]
    t[ps].append((r["time_per_step_s"] * 1e3, tm["momentum"]["mean"] * f, (tm["poisson"]["mean"] - tm["poisson_solve"]["mean"]) * f))
for ps, v in t.items():
    print(f"{ps}: ms/step median {st.median(x[0] for x in v):.3f} (n={len(v)}, {min(x[0] for x in v):.3f}-{max(x[0] for x in v):.3f}),"
          f" momentum {st.median(x[1] for x in v):.3f}, poisson-solve {st.median(x[2] for x in v):.3f} ms/step")
m = {k: st.median(x[0] for x in v) for k, v in t.items() if v}
if len(m) == 3:
    print(f"step rcp / def = {m['rcp'] / m['def']:.4f}; both / rcp = {m['both'] / m['rcp']:.4f}; both / def = {m['both'] / m['def']:.4f}")
PY
echo "end $(date -u +%FT%TZ)"

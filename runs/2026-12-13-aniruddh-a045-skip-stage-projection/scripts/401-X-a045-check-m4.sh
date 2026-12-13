#!/usr/bin/env bash
# A-045 (b61af7b), rerun of 397 (pin was a674e2a; the bundle's main is 8fb25f5 = a674e2a + kb/ only): build (warnings as errors), full ctest (test_m3 skip2), restart.bin of the branch default vs main a674e2a (bitwise,
# stock np 4, v7 keys, 40 steps), then the step time all vs 13: C1 base 40x50x48 np 4 (P-cores 0-3), 1500 steps + 5 warm-up, ABBA x 3. lab-4.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a045-check-m4; mkdir -p $O; : > $O/commit.txt
git fetch -q -f results/a045.bundle aniruddh/A-045-skip-stage-projection:refs/bundles/a045 refs/remotes/origin/main:refs/bundles/main 2>&1 | tail -n 1
for v in a045c:b61af7b main:8fb25f5; do IFS=: read -r n c <<< "$v"; ref=refs/bundles/${n%c}
  [ -d results/wt-$n ] || git worktree add -q --detach results/wt-$n $ref
  git -C results/wt-$n checkout -q -f --detach $ref && git -C results/wt-$n log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
  case "$(git -C results/wt-$n rev-parse HEAD)" in $c*) ;; *) echo "wt-$n is not at $c"; exit 1 ;; esac
  cmake -S results/wt-$n/solvers/channel395 -B results/build-$n-c -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build-$n.log 2>&1 \
    && cmake --build results/build-$n-c -j 16 >> $O/build-$n.log 2>&1 || { echo "build $n failed"; tail -n 20 $O/build-$n.log; exit 1; }
done
echo "== ctest a045 $(date -u +%FT%TZ)"; ctest --test-dir results/build-a045c-c --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"
grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log
grep -h "13:\|time.pressure_stages 13" results/build-a045c-c/test-out/m3-skip2*.log 2>/dev/null | sort | uniq -c | cut -c1-200
grep -h "^PASS\|^FAIL" results/build-a045c-c/test-out/m3-skip2*.log 2>/dev/null | sort | uniq -c | cut -c1-160
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set time.cfl=1.0"
python3 results/wt-main/solvers/channel395/tools/make_grid.py --nx 40 --ny 50 --nz 48 -o $O/grid-c1b.dat > /dev/null
one() { local b=$1 tag=$2 st=$3 extra=$4 out=$O/run-$1-$2
  OMP_NUM_THREADS=1 mpirun -n 4 --map-by pe-list=0,1,2,3:ordered $R/results/build-$b-c/channel395 -grid $O/grid-c1b.dat -init laminar $KEYS $extra \
    -steps $st -warmup 5 -stats 1000000000 -log 1000000000 -save $st -out $out > $out.stdout 2>&1 || echo "run $b $tag rc=$?"; }
one main def 40 ""; one a045c def 40 ""
echo "branch default vs main 8fb25f5 (= a674e2a + kb only): restart.bin $(cmp -s $O/run-a045c-def/restart.bin $O/run-main-def/restart.bin && echo IDENTICAL || echo DIFFERS)"
for r in 1 2 3; do for ps in all 13 13 all; do one a045c t$r-$ps-$RANDOM 1505 "--set time.pressure_stages=$ps"; done; done
python3 - $O <<'PY'
import json, sys, statistics as st
from pathlib import Path
O = Path(sys.argv[1]); t = {"all": [], "13": []}
for d in sorted(O.glob("run-a045c-t*")):
    if not (d / "run.json").exists(): continue
    j = json.load(open(d / "run.json")); ps = d.name.split("-")[3]; r = j["results"]; tm = j["timers"]
    t[ps].append((r["time_per_step_s"] * 1e3, tm["poisson"]["mean"] / tm["step"]["mean"], r.get("projections_per_step")))
for ps, v in t.items():
    print(f"pressure_stages {ps}: ms/step median {st.median(x[0] for x in v):.3f} (n={len(v)}, {min(x[0] for x in v):.3f}-{max(x[0] for x in v):.3f}),"
          f" poisson share {st.median(x[1] for x in v):.3f}, projections/step {v[0][2]}")
if t["all"] and t["13"]:
    print(f"step 13 / all = {st.median(x[0] for x in t['13']) / st.median(x[0] for x in t['all']):.4f}")
PY
echo "end $(date -u +%FT%TZ)"

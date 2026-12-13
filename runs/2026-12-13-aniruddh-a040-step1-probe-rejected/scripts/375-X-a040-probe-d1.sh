#!/usr/bin/env bash
# A-040 step 1 (commit 6d10881): the residual of a same-stage previous-step guess, before each cold stage solve, on a developed v7 field.
# Build + full ctest (test_mg 3g: the probe changes no result, its ratios match the 2-cycle residual; restart_test mg-probe: bitwise),
# then 400 steps of the v7 recipe (40x50x48 C1-395b mesh, mg, zero guess, 2 fixed mixed V(2,1) cycles, CFL 1, np 4) from the end of
# the a037 C1-395b window run (t 8039, developed) with poisson.mg_probe true. Reject A-040 if the median same-stage ratio is > 0.12
# (one cold V(2,1) contracts ~0.12: a warm single cycle could not reach two cold ones). Untimed (the probe adds exchanges). d1.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a040-probe-d1; mkdir -p $O
git fetch -q -f results/a040.bundle aniruddh/A-040-probe:refs/bundles/a040 2>&1 | tail -n 1
[ -d results/wt-a040 ] || git worktree add -q --detach results/wt-a040 refs/bundles/a040
git -C results/wt-a040 checkout -q -f --detach refs/bundles/a040 && git -C results/wt-a040 log --oneline -1 | cut -c1-100 | tee $O/commit.txt
[ "$(git -C results/wt-a040 rev-parse --short HEAD)" = 6d10881 ] || { echo "wt-a040 is not at 6d10881"; exit 1; }
W=$R/results/wt-a040; B=$R/results/build-a040
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; grep -m5 -B2 -A8 "error" $O/build.log | head -n 40; exit 1; }
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
waitidle || { echo "machine not idle"; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed" $O/ctest.log
grep -h "mg-probe" $O/ctest.log | cut -c1-200
grep -h "probe (A-040" $B/test-out/m2-mg*.log 2>/dev/null | cut -c1-330 | sort | uniq -c | head -n 12
ctest --test-dir $B -R "m2-mg" -V 2>/dev/null | grep -h "probe (A-040" | sed 's/^[0-9]*: //' | cut -c1-330 | sort | uniq -c | head -n 12
SRC=$R/results/a037/C1-395b
[ -f $SRC/restart.bin ] || { echo "no developed field at $SRC"; exit 1; }
echo "from: $(cat $SRC/restart.txt) (time, step, dt)"
KEYS="--set time.cfl=1.0 --set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
echo "== probe run $(date -u +%FT%TZ)"
OMP_NUM_THREADS=1 mpirun -n 4 --map-by pe-list=0,1,2,3:ordered $B/channel395 -grid $R/results/a037/grid-c1b.dat -init restart:$SRC/restart.bin $KEYS \
  --set poisson.mg_probe=true -steps 400 -stats 1000000000 -log 100 -save 1000000000 -out $O/run > $O/run.stdout 2>&1 || echo "probe run rc=$?"
grep -h "A-040 probe:" $O/run.stdout | cut -c1-300
python3 - $O/run/mg_probe.csv <<'ENDPY'
import csv, sys, statistics as st
rows = list(csv.DictReader(open(sys.argv[1])))
def q(v):
    v = sorted(v); n = len(v)
    return (v[int(0.25 * (n - 1) + 0.5)], st.median(v), v[int(0.75 * (n - 1) + 0.5)]) if n else (float("nan"),) * 3
print(f"{len(rows)} probed solves")
for key in ("same", "same_opt", "prev", "prev_opt"):
    allv = [float(r[key]) for r in rows if float(r[key]) >= 0]
    line = f"  {key:9s} all: q25 {q(allv)[0]:.4g} median {q(allv)[1]:.4g} q75 {q(allv)[2]:.4g} (n {len(allv)})"
    for s in ("0", "1", "2"):
        v = [float(r[key]) for r in rows if r["slot"] == s and float(r[key]) >= 0]
        line += f" | stage {s}: {q(v)[1]:.4g}"
    print(line)
same = [float(r["same"]) for r in rows if float(r["same"]) >= 0]
m = st.median(same) if same else float("nan")
print(f"verdict (task rule: reject if the median same-stage ratio > 0.12): median {m:.4g} -> {'REJECT' if m > 0.12 else 'PASS to step 2'}")
ENDPY
echo "end $(date -u +%FT%TZ)"

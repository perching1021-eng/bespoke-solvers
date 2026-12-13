#!/usr/bin/env bash
# Re-queued unchanged as 472 (was 469; applications built by job 470).
# A-058 part 2: evaluation of the SPDP OpenFOAM build (pre-registration results/of-native/prereg-a058-spdp.md, sent to orch 21:40 UTC,
# before the build or any run). lab-2, after the SPDP build (job 467). SPDP here: scalar = float (fields, fluxes, matrix coefficients),
# solveScalar = double (linear-solver vectors). Settings everywhere: tuned OpenFOAM = hygiene + D* (2 1 2) at np 4, no fvSolution edits;
# only the platform differs (linux64GccDPInt32Opt vs linux64GccSPDPInt32Opt, both stock Opt flags). Harness: defa82e (as the series).
# Pre-registered parts, run in the order (1), (3), (2) (as the native evaluation; the order does not change any rule):
# (1) solve check: stock mesh np 4, 20 steps, the tutorial IC for both builds. PASS iff no p / U solve of the SPDP run stops at maxIter
#     and the SPDP run's max continuity error (sum local) <= 10x the DP run's; else STOP (no timing, no accuracy).
# (3) paired timing: x16 np 4 (blocks of 3) and stock np 4 (blocks of 2), ABBA (DP, SPDP, SPDP, DP), cool-down + idle before each block.
# (2) accuracy: run_accuracy.sh (main 52785b5) with the SPDP build, consistent IC, T_HALF 1500, np 4 (as o007-of-consistent);
#     the equivalence judgement is done on the laptop from the fetched profiles.
R=$HOME/bespoke-solvers; cd $R || exit 1
set -u
O=$R/results/of-spdp-eval-m2; mkdir -p $O; : > $O/commit.txt
F=$R/results/OpenFOAM/OpenFOAM-v2606
[ -x $F/platforms/linux64GccSPDPInt32Opt/bin/pimpleFoam ] || { echo "SPDP pimpleFoam missing: STOP"; exit 1; }
for t in blockMesh decomposePar renumberMesh foamDictionary reconstructPar mapFields postProcess; do
  [ -x $F/platforms/linux64GccSPDPInt32Opt/bin/$t ] || { echo "SPDP $t missing: STOP"; exit 1; }; done
md5sum -c results/of-spdp-build-m2/opt-before.md5 || { echo "DP Opt platform changed: STOP"; exit 1; }
git fetch -q -f results/oftuned.bundle aniruddh/O-018-of-tuned-harness:refs/bundles/oftuned 2>&1 | tail -n 1
[ -d results/wt-oftuned ] || git worktree add -q --detach results/wt-oftuned refs/bundles/oftuned
git -C results/wt-oftuned checkout -q -f --detach refs/bundles/oftuned && git -C results/wt-oftuned log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
[ "$(git -C results/wt-oftuned rev-parse --short=7 HEAD)" = defa82e ] || { echo "wt-oftuned is not at defa82e"; exit 1; }
W=$R/results/wt-oftuned; M=aniruddh-lab-12900k-2
WA=$R/results/wt-main53
[ -d $WA ] || git worktree add -q --detach $WA 52785b5
git -C $WA checkout -q -f --detach 52785b5 && git -C $WA log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
case "$(git -C $WA rev-parse HEAD)" in 52785b5*) ;; *) echo "wt-main53 is not at 52785b5"; exit 1 ;; esac
. $W/bench/thermal.sh
# OpenFOAM environment for one precision (DP or SPDP, Opt flags), in the calling (sub)shell; checks that pimpleFoam and
# libfiniteVolume come from that platform
envof() { set +eu; . $R/results/deps/env.sh; export CPATH=$R/results/deps/prefix/include${CPATH:+:$CPATH}
  . $F/etc/bashrc WM_PRECISION_OPTION=$1 WM_COMPILE_OPTION=Opt WM_PROJECT_USER_DIR=$R/results/OpenFOAM/user; set -u
  local want=linux64Gcc$1Int32Opt
  [ "$WM_OPTIONS" = $want ] || { echo "WM_OPTIONS $WM_OPTIONS != $want"; return 1; }
  case "$(command -v pimpleFoam)" in */$want/bin/pimpleFoam) ;; *) echo "pimpleFoam not from $want"; return 1 ;; esac
  ldd "$(command -v pimpleFoam)" | grep -q "$want/lib/libfiniteVolume.so" || { echo "libfiniteVolume not from $want"; return 1; }; }
waitidle() { for i in $(seq 60); do python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.0 else 1)" && return 0; sleep 30; done; return 1; }
for b in DP SPDP; do ( envof $b && { echo "$b: $(command -v pimpleFoam | sed "s|$R/||"); $(ldd $(command -v pimpleFoam) | grep libfiniteVolume | awk '{print $3}' | sed "s|$R/||")"; } ) | tee -a $O/builds.txt; done
# OpenFOAM's default maxIter (the tutorial's fvSolution sets none), read from this source tree
MAXIT=$(grep -rhoE "defaultMaxIter_? *= *[0-9]+|defaultMaxIter_? *\( *[0-9]+ *\)" $F/src/OpenFOAM/matrices/lduMatrix/lduMatrix/ 2>/dev/null | grep -oE "[0-9]+" | head -n 1)
echo "maxIter (OpenFOAM default, from source): ${MAXIT:-not found, using 1000}" | tee $O/maxiter.txt; MAXIT=${MAXIT:-1000}

echo "== (1) solve check $(date -u +%FT%TZ)"
for b in DP SPDP; do
  ( envof $b || exit 1; cd $W && OF_TIMING_HYGIENE=1 DECOMP_N="2 1 2" MPIRUN_FLAGS='--bind-to core --map-by core' \
      bash cases/channel395/openfoam/run_baseline.sh 4 20 a058-sol-$b > $O/sol-$b.log 2>&1; echo "sol $b rc=$?" )
  cp $W/cases/channel395/openfoam/runs/a058-sol-$b-np4/log.pimpleFoam $O/sol-$b.log.pimpleFoam 2>/dev/null || true
done
python3 - $O $MAXIT <<'PY' | tee $O/solvecheck.txt
import re, sys
from pathlib import Path
O, maxit = Path(sys.argv[1]), int(sys.argv[2])
SOLVE = re.compile(r"Solving for (\w+), Initial residual = ([-+0-9.eE]+), Final residual = ([-+0-9.eE]+), No Iterations (\d+)")
CONT = re.compile(r"time step continuity errors : sum local = ([-+0-9.eE]+)")
def parse(f):
    s = Path(f).read_text()
    steps = [x for x in re.split(r"\nTime = ", s)[1:] if SOLVE.search(x)]
    solves, cont, contf = [], [], []
    for x in steps:
        ps = [m.start() for m in SOLVE.finditer(x) if m.group(1) == "p"]
        for m in SOLVE.finditer(x):
            kind = m.group(1)
            if kind == "p": kind = "pFinal" if m.start() == ps[-1] else "p"
            solves.append((kind, float(m.group(3)), int(m.group(4))))
        c = [float(c) for c in CONT.findall(x)]
        cont += c; contf += c[-1:]
    return len(steps), solves, cont, contf
res = {}
for b in ("DP", "SPDP"):
    n, sv, ct, cf = parse(O / f"sol-{b}.log.pimpleFoam")
    res[b] = (n, sv, ct, cf)
    print(f"{b}: {n} steps, {len(sv)} solves, {len(ct)} continuity lines")
    for k in sorted({x[0] for x in sv}):
        it = [x[2] for x in sv if x[0] == k]; fr = [x[1] for x in sv if x[0] == k]
        print(f"  {k}: iterations max {max(it)} median {sorted(it)[len(it) // 2]}, final residual max {max(fr):.3e}")
    print(f"  continuity sum local: max over all correctors {max(ct):.3e}, max after the final corrector {max(cf):.3e}, last {ct[-1]:.3e}")
nD, svD, ctD, cfD = res["DP"]; nS, svS, ctS, cfS = res["SPDP"]
ok_steps = nD == nS == 20
hit = [x for x in svS if x[2] >= maxit]
# the rule reads "the continuity errors": both the max over all correctors and the max after the final corrector must be <= 10x DP's
ra, rf = max(ctS) / max(ctD), max(cfS) / max(cfD)
print(f"steps 20 in both: {'PASS' if ok_steps else 'FAIL'} ({nD}, {nS})")
print(f"SPDP solves at maxIter {maxit}: {len(hit)} ({'PASS' if not hit else 'FAIL'})")
print(f"continuity max SPDP / DP: all correctors {ra:.2f}, final corrector {rf:.2f} (rule both <= 10: {'PASS' if max(ra, rf) <= 10 else 'FAIL'})")
print(f"SOLVE CHECK: {'PASS' if ok_steps and not hit and max(ra, rf) <= 10 else 'FAIL'}")
PY
grep -q "SOLVE CHECK: PASS" $O/solvecheck.txt || { echo "solve check did not pass: STOP (no timing, no accuracy)"; exit 1; }

echo "== (3) paired timing $(date -u +%FT%TZ)"
blk() { local b=$1 s=$2 st=$3 n=$4 k=$5
  thermal_wait 50 600 > /dev/null 2>&1; waitidle
  echo "-- $b $s blk $k $(date -u +%T) load $(cut -d' ' -f1 /proc/loadavg) pkg $(thermal_pkg_c 2>/dev/null || echo n/a) C"
  ( envof $b || exit 1; cd $W && DECOMP_N="2 1 2" python3 bench/run_scaling.py --parser openfoam --warmup 5 --machine $M --slug a058-$b-$s-b$k \
      --np 4 --threads 1 --repeats $n --outdir $O/t-$b-$s-b$k \
      --question "A-058 paired timing: pimpleFoam $s np 4, build $b (Opt flags), tuned = hygiene + D* (2 1 2), block $k (ABBA)" \
      --cmd "OF_TIMING_HYGIENE=1 SIZE=$s MPIRUN_FLAGS='--bind-to core --map-by core' cases/channel395/openfoam/run_baseline.sh {np} $st a058-$s" \
      > $O/t-$b-$s-b$k.log 2>&1 || echo "$b $s blk $k FAILED" ); }
k=0; for b in DP SPDP SPDP DP; do k=$((k + 1)); blk $b x16 25 3 $k; done
k=0; for b in DP SPDP SPDP DP; do k=$((k + 1)); blk $b stock 420 2 $k; done
python3 - $O <<'PY' | tee $O/timing.txt
import json, sys, statistics as st
from pathlib import Path
O = Path(sys.argv[1])
for s in ("x16", "stock"):
    v = {}
    for d in sorted(x for x in O.glob(f"t-*-{s}-b*") if x.is_dir()):
        b = d.name.split("-")[1]
        r = json.load(open(d / "record" / "record.json"))
        v.setdefault(b, []).extend(x["time_per_step_s"] for p in r["points"] for x in p["runs"])
    for b, x in v.items(): print(f"{s} np 4 {b}: s/step {[round(y, 5) for y in x]}, median {st.median(x):.5f}")
    print(f"PAIRED {s} np 4: SPDP / DP = {st.median(v['SPDP']) / st.median(v['DP']):.4f}")
PY

echo "== (2) accuracy $(date -u +%FT%TZ)"
( envof SPDP || exit 1
  T_HALF=1500 MPIRUN_FLAGS="--bind-to none" bash $WA/cases/channel395/openfoam/run_accuracy.sh 4 a058-spdp > $O/acc-run.log 2>&1; echo "acc run rc=$?" )
C=$WA/cases/channel395/openfoam/runs/a058-spdp; P=$O/spdp-prof; X=$O/extra-spdp; mkdir -p $X
if [ -f $C/log.pimpleFoam ]; then
  python3 $WA/cases/channel395/openfoam/forcing_retau.py $C/log.pimpleFoam --window 300 --from 0 --to 4500 > $X/forcing_retau.txt
  python3 $WA/cases/channel395/openfoam/to_profile.py $C --start 1500 --times 3000 4500 -o $P > $X/to_profile.txt
  python3 $WA/cases/channel395/validate/compare.py --sim $P/profile.csv --label spdp --halves spdp $P/profile_h1.csv $P/profile_h2.csv --out $X/cmp > $X/compare.txt 2>&1
  head -n 40 $C/log.pimpleFoam > $X/log.pimpleFoam.head; tail -n 40 $C/log.pimpleFoam > $X/log.pimpleFoam.tail
  grep -h "Courant Number" $C/log.pimpleFoam | awk '{print $6}' | sort -g | tail -n 1 > $X/max_courant.txt
  grep -oE "No Iterations [0-9]+" $C/log.pimpleFoam | awk -v m=$MAXIT '$3 >= m' | wc -l > $X/maxiter_hits.txt
  echo "== spdp: Re_tau $(grep -o 'Re_tau [0-9.]*' $X/to_profile.txt | head -n 3 | awk '{print $2}' | paste -sd' ' -), max Co $(cat $X/max_courant.txt), maxIter hits $(cat $X/maxiter_hits.txt)"
  tail -n 12 $X/compare.txt
else echo "spdp accuracy: no log"; fi
echo "end $(date -u +%FT%TZ)"

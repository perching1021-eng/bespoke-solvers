#!/usr/bin/env bash
# Job 475 = job 471 with part (1) replaced by AMENDMENT 1 (results/of-native/prereg-a058-native-amend1.md, sent to orch 23:35 UTC,
# after 471's rounding check FAILED (1.317e-5 > 1e-6: threshold below the solver tolerances) and before this run). Parts (2), (3) unchanged.
# A-058 evaluation of the -march=native OpenFOAM build (pre-registration results/of-native/prereg-a058-native.md, sent to orch before
# this job ran). lab-2, after the build (job 465). Settings everywhere: tuned OpenFOAM = hygiene + D* (2 1 2) at np 4, no fvSolution edits;
# only the platform differs (Opt vs OptNative). Harness: branch aniruddh/O-018-of-tuned-harness defa82e (as the tuned series).
# (1) rounding check: stock mesh np 4, 20 steps, fields written at 17 digits; max|dU|/max|U| <= 1e-6, else STOP (no timing).
# (2) paired timing screen: x16 np 4 (blocks of 3) and stock np 4 (blocks of 2), ABBA (Opt, native, native, Opt), cool-down + idle.
# (3) accuracy: run_accuracy.sh (main 52785b5) with the native build, consistent IC, T_HALF 1500, np 4 (as o007-of-consistent);
#     the equivalence judgement is done on the laptop from the fetched profiles.
R=$HOME/bespoke-solvers; cd $R || exit 1
set -u
O=$R/results/of-native-eval2-m2; mkdir -p $O; : > $O/commit.txt
F=$R/results/OpenFOAM/OpenFOAM-v2606
[ -x $F/platforms/linux64GccDPInt32OptNative/bin/pimpleFoam ] || { echo "native pimpleFoam missing: STOP"; exit 1; }
md5sum -c results/of-native-build-m2/opt-before.md5 || { echo "Opt platform changed: STOP"; exit 1; }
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
# OpenFOAM environment for one build, in the calling (sub)shell; checks that pimpleFoam and libfiniteVolume come from that platform
envof() { set +eu; . $R/results/deps/env.sh; export CPATH=$R/results/deps/prefix/include${CPATH:+:$CPATH}
  . $F/etc/bashrc WM_COMPILE_OPTION=$1 WM_PROJECT_USER_DIR=$R/results/OpenFOAM/user; set -u
  local want=linux64GccDPInt32$1
  [ "$WM_OPTIONS" = $want ] || { echo "WM_OPTIONS $WM_OPTIONS != $want"; return 1; }
  case "$(command -v pimpleFoam)" in */$want/bin/pimpleFoam) ;; *) echo "pimpleFoam not from $want"; return 1 ;; esac
  ldd "$(command -v pimpleFoam)" | grep -q "$want/lib/libfiniteVolume.so" || { echo "libfiniteVolume not from $want"; return 1; }; }
waitidle() { for i in $(seq 60); do python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.0 else 1)" && return 0; sleep 30; done; return 1; }
for b in Opt OptNative; do ( envof $b && { echo "$b: $(command -v pimpleFoam | sed "s|$R/||"); $(ldd $(command -v pimpleFoam) | grep libfiniteVolume | awk '{print $3}' | sed "s|$R/||")"; } ) | tee -a $O/builds.txt; done

echo "== (1a) control: Opt vs Opt, the original 20-step settings $(date -u +%FT%TZ)"
RS="system/controlDict:writeInterval=20;system/controlDict:writePrecision=17;system/controlDict:writeFormat=ascii;system/controlDict:writeCompression=off"
TT='system/fvSolution:solvers/p/tolerance=1e-12;system/fvSolution:solvers/p/relTol=0;system/fvSolution:solvers/pFinal/tolerance=1e-12;system/fvSolution:solvers/pFinal/relTol=0;system/fvSolution:solvers/"(U|k|nuTilda)"/tolerance=1e-12;system/fvSolution:solvers/"(U|k|nuTilda)"/relTol=0;system/fvSolution:solvers/"(U|k|nuTilda)Final"/tolerance=1e-12;system/fvSolution:solvers/"(U|k|nuTilda)Final"/relTol=0'
run20() { local b=$1 tag=$2 set=$3
  ( envof $b || exit 1; cd $W && FOAM_SET="$set" OF_TIMING_HYGIENE=1 DECOMP_N="2 1 2" MPIRUN_FLAGS='--bind-to core --map-by core' \
      bash cases/channel395/openfoam/run_baseline.sh 4 20 $tag > $O/$tag.log 2>&1; echo "$tag rc=$?" )
  grep -h "run_baseline: set" $W/cases/channel395/openfoam/runs/$tag-np4/log.foamSet 2>/dev/null | sed "s/^/  $tag: /" | head -n 12; }
run20 Opt a058-ctlA "$RS"; run20 Opt a058-ctlB "$RS"
run20 Opt a058-tight-Opt "$RS;$TT"; run20 OptNative a058-tight-OptNative "$RS;$TT"
python3 - $W/cases/channel395/openfoam/runs <<'PY' | tee $O/rounding2.txt
import re, sys
from pathlib import Path
base = Path(sys.argv[1])
def last(c):
    ts = [d for d in (c / "processor0").iterdir() if re.fullmatch(r"[0-9.eE+-]+", d.name) and float(d.name) > 0]
    return max(ts, key=lambda d: float(d.name)).name
def U(c, t):
    out = []
    for p in sorted(c.glob("processor*"), key=lambda d: int(d.name[9:])):
        s = (p / t / "U").read_text()
        i = s.index("internalField"); j = s.index("(", s.index("\n", i)); k = s.index("\n)", j)
        out += [float(x) for x in re.findall(r"[-+0-9.eE]+", s[j + 1:k])]
    return out
def cmp(x, y):
    a, b = base / f"{x}-np4", base / f"{y}-np4"
    ta, tb = last(a), last(b)
    ua, ub = U(a, ta), U(b, tb)
    assert ta == tb and len(ua) == len(ub) and ua, (ta, tb, len(ua), len(ub))
    d = max(abs(p - q) for p, q in zip(ua, ub)); m = max(abs(p) for p in ua)
    return ta, len(ua) // 3, d, m, ua == ub
t, n, d, m, same = cmp("a058-ctlA", "a058-ctlB")
print(f"(1a) Opt vs Opt, time {t}: {n} cells, max|dU| {d:.3e}, bitwise identical: {same} (rule: identical: {'PASS' if same else 'FAIL'})")
t, n, d, m, same = cmp("a058-tight-Opt", "a058-tight-OptNative")
print(f"(1b) tight tolerances, Opt vs OptNative, time {t}: {n} cells, max|dU| {d:.3e}, max|U| {m:.4f}, ratio {d / m:.3e} "
      f"(rule <= 1e-8: {'PASS' if d / m <= 1e-8 else 'FAIL'}); bitwise identical: {same}")
PY
for tag in a058-tight-Opt a058-tight-OptNative; do
  echo "$tag: max iterations per solve $(grep -oE 'No Iterations [0-9]+' $W/cases/channel395/openfoam/runs/$tag-np4/log.pimpleFoam | awk '{print $3}' | sort -n | tail -n 1)" | tee -a $O/rounding2.txt; done
grep -q "(1a).*rule: identical: PASS" $O/rounding2.txt || { echo "control not bitwise identical: the check's method is broken: STOP"; exit 1; }
grep -q "(1b).*rule <= 1e-8: PASS" $O/rounding2.txt || { echo "tight-tolerance check did not pass: STOP (no timing, no accuracy)"; exit 1; }

echo "== (2) paired timing $(date -u +%FT%TZ)"
blk() { local b=$1 s=$2 st=$3 n=$4 k=$5
  thermal_wait 50 600 > /dev/null 2>&1; waitidle
  echo "-- $b $s blk $k $(date -u +%T) load $(cut -d' ' -f1 /proc/loadavg) pkg $(thermal_pkg_c 2>/dev/null || echo n/a) C"
  ( envof $b || exit 1; cd $W && DECOMP_N="2 1 2" python3 bench/run_scaling.py --parser openfoam --warmup 5 --machine $M --slug a058-$b-$s-b$k \
      --np 4 --threads 1 --repeats $n --outdir $O/t-$b-$s-b$k \
      --question "A-058 paired timing: pimpleFoam $s np 4, build $b, tuned = hygiene + D* (2 1 2), block $k (ABBA)" \
      --cmd "OF_TIMING_HYGIENE=1 SIZE=$s MPIRUN_FLAGS='--bind-to core --map-by core' cases/channel395/openfoam/run_baseline.sh {np} $st a058-$s" \
      > $O/t-$b-$s-b$k.log 2>&1 || echo "$b $s blk $k FAILED" ); }
k=0; for b in Opt OptNative OptNative Opt; do k=$((k + 1)); blk $b x16 25 3 $k; done
k=0; for b in Opt OptNative OptNative Opt; do k=$((k + 1)); blk $b stock 420 2 $k; done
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
    print(f"PAIRED {s} np 4: native / Opt = {st.median(v['OptNative']) / st.median(v['Opt']):.4f}")
PY

echo "== (3) accuracy $(date -u +%FT%TZ)"
( envof OptNative || exit 1
  T_HALF=1500 MPIRUN_FLAGS="--bind-to none" bash $WA/cases/channel395/openfoam/run_accuracy.sh 4 a058-native > $O/acc-run.log 2>&1; echo "acc run rc=$?" )
C=$WA/cases/channel395/openfoam/runs/a058-native; P=$O/native-prof; X=$O/extra-native; mkdir -p $X
if [ -f $C/log.pimpleFoam ]; then
  python3 $WA/cases/channel395/openfoam/forcing_retau.py $C/log.pimpleFoam --window 300 --from 0 --to 4500 > $X/forcing_retau.txt
  python3 $WA/cases/channel395/openfoam/to_profile.py $C --start 1500 --times 3000 4500 -o $P > $X/to_profile.txt
  python3 $WA/cases/channel395/validate/compare.py --sim $P/profile.csv --label native --halves native $P/profile_h1.csv $P/profile_h2.csv --out $X/cmp > $X/compare.txt 2>&1
  head -n 40 $C/log.pimpleFoam > $X/log.pimpleFoam.head; tail -n 40 $C/log.pimpleFoam > $X/log.pimpleFoam.tail
  grep -h "Courant Number" $C/log.pimpleFoam | awk '{print $6}' | sort -g | tail -n 1 > $X/max_courant.txt
  echo "== native: Re_tau $(grep -o 'Re_tau [0-9.]*' $X/to_profile.txt | head -n 3 | awk '{print $2}' | paste -sd' ' -), max Co $(cat $X/max_courant.txt)"
  tail -n 12 $X/compare.txt
else echo "native accuracy: no log"; fi
echo "end $(date -u +%FT%TZ)"

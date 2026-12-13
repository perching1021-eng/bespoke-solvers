# External review ITEM 2: the full 9-point series for TUNED pimpleFoam (pre-registration results/oftuned/prereg-item2.md + the 20:57 UTC
# amendment), ONE machine, nothing else queued during it. Harness: branch aniruddh/O-018-of-tuned-harness defa82e (hygiene mode +
# FOAM_SET + DECOMP_N per-NP map). Needs: MACHINE, O, TID (config id), TSET (FOAM_SET, '' for decomposition only), TDN (DECOMP_N map).
# 1. Paired control, same session, x16 np 4, 3 runs per block, order hyg-stock tuned | (series) | tuned hyg-stock: tuned vs hygiene stock.
# 2. The tuned series: bench/perf_channel395.sh OF_ONLY=1, stock / x4 / x16 at np 1, 2, 4, 5 repeats, the harness's thermal precondition
#    (COOL_C 50). The tuned control blocks bracket it (+-3 % of the series' x16 np 4 point).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
mkdir -p $O
git fetch -q -f results/oftuned.bundle aniruddh/O-018-of-tuned-harness:refs/bundles/oftuned 2>&1 | tail -n 1
[ -d results/wt-oftuned ] || git worktree add -q --detach results/wt-oftuned refs/bundles/oftuned
git -C results/wt-oftuned checkout -q -f --detach refs/bundles/oftuned && git -C results/wt-oftuned log --oneline -1 | cut -c1-100 | tee $O/commit.txt
[ "$(git -C results/wt-oftuned rev-parse --short=7 HEAD)" = defa82e ] || { echo "wt-oftuned is not at defa82e"; exit 1; }
W=$R/results/wt-oftuned
echo "tuned $TID: FOAM_SET [$TSET], DECOMP_N [$TDN]" | tee -a $O/commit.txt
waitidle() { for i in $(seq 60); do python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.0 else 1)" && return 0; sleep 30; done; return 1; }
ctl() { local tag=$1 fs=$2 dn=$3; echo "-- control $tag $(date -u +%T) load $(cut -d' ' -f1 /proc/loadavg) pkg $(bash -c ". $W/bench/thermal.sh; thermal_pkg_c" 2>/dev/null || echo n/a) C"
  (cd $W && FOAM_SET="$fs" DECOMP_N="$dn" python3 bench/run_scaling.py --parser openfoam --warmup 5 --machine $MACHINE --slug oftuned-ctl-$tag --np 4 --threads 1 --repeats 3 \
    --outdir $O/ctl-$tag --question "ITEM 2 paired control ($tag): pimpleFoam x16 np 4, hygiene 1, FOAM_SET [$fs], DECOMP_N [$dn], same session as the tuned series" \
    --cmd "OF_TIMING_HYGIENE=1 SIZE=x16 MPIRUN_FLAGS='--bind-to core --map-by core' cases/channel395/openfoam/run_baseline.sh {np} 25 perf-x16" 2>&1 | tail -n 1); }
waitidle || { echo "machine not idle"; exit 1; }
echo "== controls pre $(date -u +%FT%TZ)"
ctl pre-hyg "" ""; ctl pre-tuned "$TSET" "$TDN"
SER=$W/results/bench/perf-$MACHINE; [ -d $SER ] && mv $SER $SER.old-$(date +%s)
waitidle
echo "== tuned series start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
(cd $W && OF_ONLY=1 OF_TIMING_HYGIENE=1 FOAM_SET="$TSET" DECOMP_N="$TDN" RECORD=0 bash bench/perf_channel395.sh $MACHINE "stock x4 x16") > $O/perf.txt 2>&1
echo "perf rc=$?"; tail -n 4 $O/perf.txt; cp -r $SER $O/series
waitidle
echo "== controls post $(date -u +%FT%TZ)"
ctl post-tuned "$TSET" "$TDN"; ctl post-hyg "" ""
python3 - $O <<'PY'
import json, sys, re, statistics as st
from pathlib import Path
O = Path(sys.argv[1])
def tps(rec):
    r = json.load(open(rec)); return [x["time_per_step_s"] for p in r["points"] for x in p["runs"]]
c = {t: tps(O / f"ctl-{t}" / "record" / "record.json") for t in ("pre-hyg", "pre-tuned", "post-tuned", "post-hyg")}
for t, v in c.items(): print(f"control {t}: s/step {[round(x, 5) for x in v]}, median {st.median(v):.5f}")
h, tu = c["pre-hyg"] + c["post-hyg"], c["pre-tuned"] + c["post-tuned"]
print(f"PAIRED x16 np 4 (6 + 6): tuned / hygiene stock = {st.median(tu) / st.median(h):.4f}  (hygiene {st.median(h):.5f}, tuned {st.median(tu):.5f})")
ser = O / "series"
for s in ("stock", "x4", "x16"):
    r = json.load(open(ser / f"of-{s}" / "record" / "record.json"))
    pts = {p["np"]: p for p in r["points"]}
    sets = sorted(set(re.findall(r"^# run_baseline: (set .*|decomposition .*)$", "".join(f.read_text() for f in sorted((ser / f"of-{s}" / "runs").glob("*/stdout.txt"))), re.M)))
    print(f"series {s}: " + ", ".join(f"np {n} {pts[n]['median_time_per_step_s']:.5f} s (spread {pts[n]['spread_pct']:.1f} %)" for n in sorted(pts)) + f"; {'; '.join(sets)}")
    if s == "x16":
        p4 = pts[4]["median_time_per_step_s"]
        for t in ("pre-tuned", "post-tuned"): print(f"control {t} vs series x16 np 4 {p4:.5f}: {100 * (st.median(c[t]) / p4 - 1):+.2f} % (rule +-3 %)")
PY
echo "end $(date -u +%FT%TZ)"

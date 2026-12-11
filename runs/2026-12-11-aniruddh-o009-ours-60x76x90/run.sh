#!/usr/bin/env bash
# O-009 evidence: our solver on a mesh refined 1.5x in EVERY direction from the scorecard mesh 40x50x60 -> 60x76x90 (ny even,
# same grading 10.7028), Re_tau 395, time.cfl 1.0, same protocol as the 590 hold-out (run590.sh): laminar start to t ~ 1500,
# then restart, 200 time units buffer, statistics over 2000 time units (~15.8 eddy turnovers). 4 ranks x 1 thread, P-cores.
main() {
  cd /home/bespoke/bespoke-solvers || exit 1
  local B=results/build-a007 O=results/o009 G=results/o009/grid-60x76x90.dat
  python3 results/wt-main/solvers/channel395/tools/make_grid.py --nx 60 --ny 76 --nz 90 -o $G
  local SET=(--set time.cfl=1.0)
  local MP=(mpirun -n 4 --map-by core --bind-to core)
  export OMP_NUM_THREADS=1
  echo "== stage 1 start $(date -u +%FT%TZ)"
  "${MP[@]}" $B/channel395 -grid $G "${SET[@]}" -init laminar -steps 12000 -stats 100000000 -log 500 -save 2000 \
    -out $O/s1 > $O/s1.stdout 2>&1
  echo "stage 1 rc=$? $(cat $O/s1/restart.txt) $(date -u +%FT%TZ)"
  local plan
  plan=$(python3 - "$O/s1/log.txt" <<'PY'
import re, sys, math
rows = [l.split() for l in open(sys.argv[1]) if re.match(r"^\[.*INFO \] +\d+ +[\d.]+ +[\d.]+ ", l)]
st = [(int(r[5]), float(r[6])) for r in rows]
(n0, t0), (n1, t1) = st[-9], st[-1]
dt = (t1 - t0) / (n1 - n0)
buf, win, every = math.ceil(200 / dt), math.ceil(2000 / dt), max(1, round(2 / dt))
print(buf + win, buf, every, f"{dt:.5f}", f"{t1:.1f}")
PY
)
  set -- $plan
  echo "stage 2 plan: steps $1 stats.start $2 every $3 (recent dt $4, stage-1 end t $5)"
  "${MP[@]}" $B/channel395 -grid $G "${SET[@]}" -init restart:$O/s1/restart.bin -steps "$1" -stats "$2" -every "$3" \
    -log 500 -save 4000 -out $O/s2 > $O/s2.stdout 2>&1
  echo "stage 2 rc=$? $(cat $O/s2/restart.txt) $(date -u +%FT%TZ)"
  echo "== done"
}
main "$@"; exit

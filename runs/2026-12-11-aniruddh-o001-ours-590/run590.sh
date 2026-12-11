#!/usr/bin/env bash
# O-001: Re_tau 590 hold-out of channel395, grid derived from the 40x50x60 395 grid (cases/channel395/grid_policy.py --re 590 --nz395 60).
# Stage 1: laminar + noise -> t ~ 1500, no statistics. Stage 2: restart, 200 time units buffer, then statistics over 2000 time units.
main() {
  cd /home/bespoke/bespoke-solvers || exit 1
  local B=results/build-a006 O=results/o001 G=results/o001/grid-590-z2.dat
  local SET=(--set case.Ubulk=0.21907 --set case.re_tau_target=590 --set time.cfl=1.0)
  echo "== stage 1 start $(date -u +%FT%TZ)"
  mpirun --bind-to none -n 2 $B/channel395 -grid $G "${SET[@]}" -init laminar -steps 14000 -stats 1000000 -log 500 -save 2000 \
    -out $O/s1 > $O/s1.stdout 2>&1
  echo "stage 1 rc=$? $(cat $O/s1/restart.txt) $(date -u +%FT%TZ)"
  # mean dt over the last 4000 steps of stage 1 (log every 500)
  local plan
  plan=$(python3 - "$O/s1/log.txt" <<'PY'
import re, sys, math
rows = [l.split() for l in open(sys.argv[1]) if re.match(r"^\[.*INFO \] +\d+ +[\d.]+ +[\d.]+ ", l)]
st = [(int(r[5]), float(r[6])) for r in rows]
(n0, t0), (n1, t1) = st[-9], st[-1]
dt = (t1 - t0) / (n1 - n0)
buf, win, every = math.ceil(200 / dt), math.ceil(2000 / dt), max(1, round(2 / dt))
print(buf + win, buf, every, f"{dt:.5f}")
PY
)
  set -- $plan
  echo "stage 2 plan: steps $1 stats.start $2 every $3 (recent dt $4)"
  mpirun --bind-to none -n 2 $B/channel395 -grid $G "${SET[@]}" -init restart:$O/s1/restart.bin -steps "$1" -stats "$2" -every "$3" \
    -log 500 -save 4000 -out $O/s2 > $O/s2.stdout 2>&1
  echo "stage 2 rc=$? $(cat $O/s2/restart.txt) $(date -u +%FT%TZ)"
  echo "== done"
}
main "$@"; exit

#!/usr/bin/env bash
# O-014 scorecard v1: refined (o009) and hold-out (o001) runs re-made with the main build (397a509), plans fixed in advance (log DECISION).
cd /home/bespoke/bespoke-solvers || exit 1
B=results/build-acc20
plan() { python3 - "$1" "$2" <<'PY'
import re, sys, math
rows = [l.split() for l in open(sys.argv[1]) if re.match(r"^\[.*INFO \] +\d+ +[\d.]+ +[\d.]+ ", l)]
st = [(int(r[5]), float(r[6])) for r in rows]
(n0, t0), (n1, t1) = st[-9], st[-1]
dt = (t1 - t0) / (n1 - n0)
buf, win, every = math.ceil(200 / dt), math.ceil(float(sys.argv[2]) / dt), max(1, round(2 / dt))
print(buf + win, buf, every, f"{dt:.5f}")
PY
}
echo "== refined start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
set -- $(plan results/o009/s1/log.txt 3000); echo "refined plan: steps $1 stats.start $2 every $3 (dt $4)"
OMP_NUM_THREADS=1 nice -n 5 mpirun -n 4 --map-by core --bind-to core $B/channel395 -grid results/o009/grid-60x76x90.dat --set time.cfl=1.0 \
  -init restart:results/o009/s1/restart.bin -steps "$1" -stats "$2" -every "$3" -log 500 -save 100000000 -out results/o009/s2-v1 > results/o009/s2-v1.stdout 2>&1
echo "refined rc=$? $(cat results/o009/s2-v1/restart.txt 2>/dev/null) $(date -u +%FT%TZ)"
echo "== holdout start $(date -u +%FT%TZ)"
set -- $(plan results/o001/s1/log.txt 2000); echo "holdout plan: steps $1 stats.start $2 every $3 (dt $4)"
OMP_NUM_THREADS=6 nice -n 5 mpirun --bind-to none -n 2 $B/channel395 -grid results/o001/grid-590-z2.dat --set case.Ubulk=0.21907 \
  --set case.re_tau_target=590 --set time.cfl=1.0 -init restart:results/o001/s1/restart.bin -steps "$1" -stats "$2" -every "$3" \
  -log 500 -save 100000000 -out results/o001/s2-v1 > results/o001/s2-v1.stdout 2>&1
echo "holdout rc=$? $(cat results/o001/s2-v1/restart.txt 2>/dev/null) $(date -u +%FT%TZ)"
echo "== done"

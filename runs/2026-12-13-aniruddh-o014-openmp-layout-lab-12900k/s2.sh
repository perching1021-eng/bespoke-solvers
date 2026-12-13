#!/usr/bin/env bash
# O-014 o014ref2 stage 2 on the remote desktop (laptop run killed at step 33000 by the human). Stage 1 = the laptop's
# s1/restart.bin (md5 4c282405..., t=2112.4, 18000 steps from laminar), copied. Same plan as results/o014ref2/run.sh
# (fixed in advance): 200 time units buffer + 3000 units of statistics, time.cfl 1.0. Different machine/build from stage 1:
# fine for an accuracy test (stage 1 is spin-up only); stated in the record notes.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env.sh
B=results/build O=results/o014ref2 G=results/o014ref2/grid-90x114x135.dat
: ${NP:=4} ${NT:=2} ${MAP:=core:PE=2}
export OMP_NUM_THREADS=$NT OMP_PLACES=cores OMP_PROC_BIND=close
MP=(mpirun -n $NP --map-by $MAP --bind-to core)
set -- $(python3 - "$O/s1/log.txt" <<'PY'
import re, sys, math
rows = [l.split() for l in open(sys.argv[1]) if re.match(r"^\[.*INFO \] +\d+ +[\d.]+ +[\d.]+ ", l)]
st = [(int(r[5]), float(r[6])) for r in rows]
(n0, t0), (n1, t1) = st[-9], st[-1]
dt = (t1 - t0) / (n1 - n0)
buf, win, every = math.ceil(200 / dt), math.ceil(3000 / dt), max(1, round(2 / dt))
print(buf + win, buf, every, f"{dt:.5f}", f"{t1:.1f}")
PY
)
echo "== stage 2 start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg) layout np $NP x omp $NT map $MAP"
echo "stage 2 plan: steps $1 stats.start $2 every $3 (recent dt $4, stage-1 end t $5)"
"${MP[@]}" $B/channel395 -grid $G --set time.cfl=1.0 -init restart:$O/s1/restart.bin -steps "$1" -stats "$2" -every "$3" -log 500 -save 4000 -out $O/s2 > $O/s2.stdout 2>&1
echo "stage 2 rc=$? $(cat $O/s2/restart.txt) $(date -u +%FT%TZ)"
echo "== done"

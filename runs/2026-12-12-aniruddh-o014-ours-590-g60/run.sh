# O-014 (speculative until orch picks the scorecard mesh): Re_tau 590 hold-out for the 60x76x90 scorecard mesh candidate.
# Grid = the same wall-unit policy as O-001 (cases/channel395/grid_policy.py with base 60 x 2*38, nz395 90): 90x114x135, R 10.7028,
# Ubulk 0.21907, re_tau_target 590. Same keys and steps as results/o001/run590.sh (the 40x50x60 hold-out), scaled:
# stage 1 laminar + noise to t ~ 1500 (21000 steps at dt ~ 0.07), stage 2 = 200 units buffer + 2000 units of statistics (23.6 turnovers).
O=results/o014h590; G=$O/grid-590-g60.dat; B=results/build
mkdir -p $O
python3 solvers/channel395/tools/make_grid.py --nx 90 --ny 114 --nz 135 --ratio 10.7028 -o $G
SET=(--set case.Ubulk=0.21907 --set case.re_tau_target=590 --set time.cfl=1.0)
MP=(mpirun -n $QNP $QPIN)
echo "== stage 1 start $(date -u +%FT%TZ)"
"${MP[@]}" $B/channel395 -grid $G "${SET[@]}" -init laminar -steps 21000 -stats 100000000 -log 500 -save 3000 -out $O/s1 > $O/s1.stdout 2>&1
echo "stage 1 rc=$? $(cat $O/s1/restart.txt) $(date -u +%FT%TZ)"
set -- $(python3 - "$O/s1/log.txt" <<'PY'
import re, sys, math
rows = [l.split() for l in open(sys.argv[1]) if re.match(r"^\[.*INFO \] +\d+ +[\d.]+ +[\d.]+ ", l)]
st = [(int(r[5]), float(r[6])) for r in rows]
(n0, t0), (n1, t1) = st[-9], st[-1]
dt = (t1 - t0) / (n1 - n0)
buf, win, every = math.ceil(200 / dt), math.ceil(2000 / dt), max(1, round(2 / dt))
print(buf + win, buf, every, f"{dt:.5f}", f"{t1:.1f}")
PY
)
echo "stage 2 plan: steps $1 stats.start $2 every $3 (recent dt $4, stage-1 end t $5)"
"${MP[@]}" $B/channel395 -grid $G "${SET[@]}" -init restart:$O/s1/restart.bin -steps "$1" -stats "$2" -every "$3" -log 500 -save 4000 -out $O/s2 > $O/s2.stdout 2>&1
rc=$?
echo "stage 2 rc=$rc $(cat $O/s2/restart.txt) $(date -u +%FT%TZ)"
exit $rc

#!/usr/bin/env bash
# Bitwise restart check (A-001, T-016): on the same ranks, 20 steps in one run must give exactly the
# same restart.bin (u, v, w, p) as 10 steps, a restart, and 10 more steps. WALE is on (the default),
# so the eddy viscosity is covered too. Runs on 1 and 4 ranks, each with fixed dt and with adaptive dt
# (time.cfl = 1, A-007: restart.txt carries dt, so the resumed run continues with the same dt sequence),
# and both again with time.pressure_stages=last (O-016; guess previous: p^n is in restart.bin, so no state is lost; the extrapolated
# guess is not covered, a restart starts it from p^n by design); prints one line per case.
# Also (A-032): poisson.projection_fused true == false, bitwise, with FFT and multigrid.
# Also (A-038): run.node_blocks true == false, bitwise (virtual nodes, multigrid; below).
# Also (A-041): poisson.mg_ca_smooth true == false, bitwise, with multigrid (below).
# Also (A-034): sgs.wale_simd true vs false, NOT bitwise (FMA contraction differs between the vector and scalar loops): the key must take
# effect and the two restart.bin agree to 1e-12 absolute.
#   bash tests/restart_test.sh
# Env (set by ctest, same as run_tests.sh): BIN (folder with channel395), GRID, OUT_DIR, MPIRUN, MPIRUN_FLAGS
set -u
here=$(cd "$(dirname "$0")/.." && pwd)
cd "$here" || exit 1
out=${OUT_DIR:-build/out}/restart
G=${GRID:-case/grid.dat}
bin=${BIN:-./build}/channel395
fail=0
for n in 1 4; do
 for mode in fixed adaptive last last-adaptive; do
  d=$out/np$n-$mode
  rm -rf "$d"
  mkdir -p "$d/full" "$d/half" "$d/resumed"
  extra=()
  [[ "$mode" == *adaptive ]] && extra+=(--set time.cfl=1)
  [[ "$mode" == last* ]] && extra+=(--set time.pressure_stages=last --set time.pressure_guess=previous)
  run() {  # run <outdir> <steps> [more options]: 300 s timeout so a deadlock fails instead of hanging
    local o=$1 s=$2; shift 2
    # shellcheck disable=SC2086
    timeout 300 ${MPIRUN:-mpirun} -n "$n" ${MPIRUN_FLAGS:---map-by :OVERSUBSCRIBE} "$bin" -grid "$G" \
      -steps "$s" -save "$s" -stats 1000 -log "$s" -out "$o" "${extra[@]}" "$@" >"$o/stdout.txt" 2>&1
  }
  run "$d/full" 20 -init laminar && run "$d/half" 10 -init laminar &&
    run "$d/resumed" 10 -init "restart:$d/half/restart.bin"
  rc=$?
  dt=$(awk '{print $3}' "$d/full/restart.txt" 2>/dev/null)
  if [ $rc -ne 0 ]; then
    printf 'FAIL  restart-%-13s ranks=%-2s (a run failed, rc=%s; see %s/*/stdout.txt)\n' "$mode" "$n" "$rc" "$d"
    fail=1
  elif [[ "$mode" == *adaptive ]] && awk -v x="$dt" 'BEGIN{exit !(x == 0.3)}'; then
    printf 'FAIL  restart-%-13s ranks=%-2s (dt stayed at the first-step 0.3: adaptive dt not active)\n' "$mode" "$n"
    fail=1
  elif cmp -s "$d/full/restart.bin" "$d/resumed/restart.bin" &&
       [ "$(cat "$d/full/restart.txt")" = "$(cat "$d/resumed/restart.txt")" ]; then
    printf 'PASS  restart-%-13s ranks=%-2s (20 steps == 10 + restart + 10, bitwise; time, steps, dt: %s)\n' "$mode" "$n" \
      "$(tr '\n' ' ' <"$d/full/restart.txt")"
  else
    printf 'FAIL  restart-%-13s ranks=%-2s (restart.bin or restart.txt differ: %s/full vs %s/resumed)\n' "$mode" "$n" "$d" "$d"
    fail=1
  fi
 done
 # the last cases must not be vacuous: one projection per step gives a different field than three
 if cmp -s "$out/np$n-fixed/full/restart.bin" "$out/np$n-last/full/restart.bin"; then
   printf 'FAIL  restart-last-differs ranks=%-2s (time.pressure_stages=last gave the same field as all: option not active?)\n' "$n"
   fail=1
 fi
done
# A-032: poisson.projection_fused on (the default) and off give the same restart.bin, bitwise, with FFT and multigrid, all three
# projections per step and the last-stage projection (bulk summed in the correction loop, or by bulk()), on 1 and 4 ranks.
for n in 1 4; do
 for sv in fft mg mg-last; do
  d=$out/proj-np$n-$sv
  rm -rf "$d"
  mkdir -p "$d/on" "$d/off"
  extra=()
  [[ "$sv" == mg* ]] && extra+=(--set poisson.solver=mg --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2)
  [[ "$sv" == *last ]] && extra+=(--set time.pressure_stages=last --set time.pressure_guess=previous)
  ok=1
  for f in on off; do
    v=true; [ "$f" = off ] && v=false
    # shellcheck disable=SC2086
    timeout 300 ${MPIRUN:-mpirun} -n "$n" ${MPIRUN_FLAGS:---map-by :OVERSUBSCRIBE} "$bin" -grid "$G" -steps 12 -save 12 \
      -stats 1000 -log 12 -out "$d/$f" -init laminar "${extra[@]}" --set poisson.projection_fused=$v >"$d/$f/stdout.txt" 2>&1 || ok=0
  done
  if [ $ok -eq 0 ]; then
    printf 'FAIL  projection-fused-%-8s ranks=%-2s (a run failed; see %s/*/stdout.txt)\n' "$sv" "$n" "$d"
    fail=1
  elif ! grep -q "Projection: fused" "$d/on/stdout.txt" || ! grep -q "Projection: separate" "$d/off/stdout.txt"; then
    printf 'FAIL  projection-fused-%-8s ranks=%-2s (the key did not take effect)\n' "$sv" "$n"
    fail=1
  elif cmp -s "$d/on/restart.bin" "$d/off/restart.bin"; then
    printf 'PASS  projection-fused-%-8s ranks=%-2s (fused == separate passes after 12 steps, bitwise)\n' "$sv" "$n"
  else
    printf 'FAIL  projection-fused-%-8s ranks=%-2s (restart.bin differs: %s/on vs %s/off)\n' "$sv" "$n" "$d" "$d"
    fail=1
  fi
 done
done
# A-034: sgs.wale_simd on (the default, WALE by rows under omp simd) and off (the scalar loop). Not bitwise: under GCC's default
# -ffp-contract=fast the vector loop fuses different multiply-adds than the scalar loop (identical with -ffp-contract=off, lab-2 job 345),
# a rounding-level change whose accuracy was checked against the gate (A-035). So: the key takes effect, and after 12 steps from laminar on
# 1 and 4 ranks the two restart.bin (u, v, w, p, raw doubles) agree to 1e-12 absolute (measured: ~4e-16). A wrong index would be >~1e-6.
for n in 1 4; do
  d=$out/wale-np$n
  rm -rf "$d"
  mkdir -p "$d/on" "$d/off"
  ok=1
  for f in on off; do
    v=true; [ "$f" = off ] && v=false
    # shellcheck disable=SC2086
    timeout 300 ${MPIRUN:-mpirun} -n "$n" ${MPIRUN_FLAGS:---map-by :OVERSUBSCRIBE} "$bin" -grid "$G" -steps 12 -save 12 \
      -stats 1000 -log 12 -out "$d/$f" -init laminar --set sgs.wale_simd=$v >"$d/$f/stdout.txt" 2>&1 || ok=0
  done
  if [ $ok -eq 0 ]; then
    printf 'FAIL  wale-simd ranks=%-2s (a run failed; see %s/*/stdout.txt)\n' "$n" "$d"
    fail=1
  elif ! grep -q "WALE: rows, omp simd" "$d/on/stdout.txt" || ! grep -q "WALE: scalar loop" "$d/off/stdout.txt"; then
    printf 'FAIL  wale-simd ranks=%-2s (the key did not take effect)\n' "$n"
    fail=1
  else
    diff=$(python3 - "$d/on/restart.bin" "$d/off/restart.bin" <<'PY'
import sys
from array import array
a, b = array("d"), array("d")
a.frombytes(open(sys.argv[1], "rb").read())
b.frombytes(open(sys.argv[2], "rb").read())
print("size" if len(a) != len(b) or not a else max(abs(x - y) for x, y in zip(a, b)))
PY
)
    if [ "$diff" != size ] && python3 -c "import sys; sys.exit(0 if float(sys.argv[1]) <= 1e-12 else 1)" "$diff"; then
      printf 'PASS  wale-simd ranks=%-2s (rows under omp simd vs scalar loop after 12 steps: max |diff| %s <= 1e-12)\n' "$n" "$diff"
    else
      printf 'FAIL  wale-simd ranks=%-2s (restart.bin max |diff| %s > 1e-12: %s/on vs %s/off)\n' "$n" "$diff" "$d" "$d"
      fail=1
    fi
  fi
done
# A-038: run.node_blocks (node-aware placement) on and off give the same restart.bin, bitwise: Cartesian ranks keep their coordinates
# and every reduction its order; only the process holding each rank changes. Virtual nodes (run.node_size) on one machine, multigrid
# on a px x 1 x pz grid: np 4 as 2 x 1 x 2 with 2 ranks per node (blocks 2 x 1 x 1) and np 6 as 2 x 1 x 3 with 2 per node.
for c in 4:2:2 6:2:2; do
  IFS=: read -r n px ns <<< "$c"
  d=$out/node-np$n
  rm -rf "$d"
  mkdir -p "$d/on" "$d/off"
  ok=1
  for f in on off; do
    v=true; [ "$f" = off ] && v=false
    # shellcheck disable=SC2086
    timeout 300 ${MPIRUN:-mpirun} -n "$n" ${MPIRUN_FLAGS:---map-by :OVERSUBSCRIBE} "$bin" -grid "$G" -steps 12 -save 12 \
      -stats 1000 -log 12 -out "$d/$f" -init laminar --set poisson.solver=mg --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 \
      --set run.px=$px --set run.dims=1,0 --set run.node_size=$ns --set run.node_blocks=$v >"$d/$f/stdout.txt" 2>&1 || ok=0
  done
  line=$(grep -ho "node placement: .*" "$d/on/stdout.txt" | head -n 1)
  if [ $ok -eq 0 ]; then
    printf 'FAIL  node-blocks ranks=%-2s (a run failed; see %s/*/stdout.txt)\n' "$n" "$d"
    fail=1
  elif [[ "$line" != *"blocks "* ]] || ! grep -q "default order: run.node_blocks off" "$d/off/stdout.txt"; then
    printf 'FAIL  node-blocks ranks=%-2s (the key did not take effect: %s)\n' "$n" "$line"
    fail=1
  elif cmp -s "$d/on/restart.bin" "$d/off/restart.bin"; then
    printf 'PASS  node-blocks ranks=%-2s (node-block placement == default order after 12 steps, bitwise; %s)\n' "$n" "${line#node placement: }"
  else
    printf 'FAIL  node-blocks ranks=%-2s (restart.bin differs: %s/on vs %s/off)\n' "$n" "$d" "$d"
    fail=1
  fi
done
# A-041: poisson.mg_ca_smooth (2-deep multigrid ghosts, one exchange per smoothing sweep) on and off give the same restart.bin, bitwise,
# on 1 and 4 ranks (all three projections, and the last-stage one on 4); on 4 ranks halo exchanges per step must drop.
for c in 1:mg 4:mg 4:mg-last; do
  IFS=: read -r n sv <<< "$c"
  d=$out/ca-np$n-$sv
  rm -rf "$d"
  mkdir -p "$d/on" "$d/off"
  extra=(--set poisson.solver=mg --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2)
  [[ "$sv" == *last ]] && extra+=(--set time.pressure_stages=last --set time.pressure_guess=previous)
  ok=1
  for f in on off; do
    v=true; [ "$f" = off ] && v=false
    # shellcheck disable=SC2086
    timeout 300 ${MPIRUN:-mpirun} -n "$n" ${MPIRUN_FLAGS:---map-by :OVERSUBSCRIBE} "$bin" -grid "$G" -steps 12 -save 12 \
      -stats 1000 -log 12 -out "$d/$f" -init laminar "${extra[@]}" --set poisson.mg_ca_smooth=$v >"$d/$f/stdout.txt" 2>&1 || ok=0
  done
  hx=$(python3 -c "import json,sys; r=[json.load(open(x + '/run.json')) for x in sys.argv[1:3]]; print(' '.join(str(j['results']['halo_exchanges_per_step']) + ':' + str(j['results'].get('poisson_mg_ca_smooth', '?')) for j in r))" "$d/on" "$d/off" 2>/dev/null)
  read -r hon hoff <<< "$hx"
  if [ $ok -eq 0 ]; then
    printf 'FAIL  mg-ca-smooth-%-7s ranks=%-2s (a run failed; see %s/*/stdout.txt)\n' "$sv" "$n" "$d"
    fail=1
  elif [ "${hon#*:}" != true ] || [ "${hoff#*:}" != false ] || { [ "$n" -gt 1 ] && ! python3 -c "import sys; sys.exit(0 if float(sys.argv[1]) < float(sys.argv[2]) else 1)" "${hon%%:*}" "${hoff%%:*}"; }; then
    printf 'FAIL  mg-ca-smooth-%-7s ranks=%-2s (the key did not take effect: halo exchanges per step %s on, %s off)\n' "$sv" "$n" "$hon" "$hoff"
    fail=1
  elif cmp -s "$d/on/restart.bin" "$d/off/restart.bin"; then
    printf 'PASS  mg-ca-smooth-%-7s ranks=%-2s (2-deep == 1-deep ghosts after 12 steps, bitwise; halo exchanges per step %s vs %s)\n' "$sv" "$n" "${hon%%:*}" "${hoff%%:*}"
  else
    printf 'FAIL  mg-ca-smooth-%-7s ranks=%-2s (restart.bin differs: %s/on vs %s/off)\n' "$sv" "$n" "$d" "$d"
    fail=1
  fi
done
exit $fail

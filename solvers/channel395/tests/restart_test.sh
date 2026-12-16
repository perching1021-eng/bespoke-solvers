#!/usr/bin/env bash
# Bitwise restart check (A-001, T-016): on the same ranks, 20 steps in one run must give exactly the
# same restart.bin (u, v, w, p) as 10 steps, a restart, and 10 more steps. WALE is on (the default),
# so the eddy viscosity is covered too. Runs on 1 and 4 ranks, each with fixed dt and with adaptive dt
# (time.cfl = 1, A-007: restart.txt carries dt, so the resumed run continues with the same dt sequence),
# and both again with time.pressure_stages=last (O-016; guess previous: p^n is in restart.bin, so no state is lost; the extrapolated
# guess is not covered, a restart starts it from p^n by design); prints one line per case.
# Also (A-061 A7): time.pressure_guess=extrapolated uses p^n on the first two steps of a fresh run (the second step's p^{n-1} would be the
# initial pressure, 0): 2 steps extrapolated == previous, bitwise; 3 steps differ (the key is active).
# Also (A-032): poisson.projection_fused true == false, bitwise, with FFT and multigrid.
# Also (A-038): run.node_blocks true == false, bitwise (virtual nodes, multigrid; below).
# Also (A-042): poisson.reductions_fused true vs false, NOT bitwise (below); and a restart with the v7 multigrid keys (mixed precision)
# is exact with the key on and off (bitwise, below).
# Also (A-041): poisson.mg_ca_smooth true == false, bitwise, with multigrid (below).
# Also (A-034): sgs.wale_simd true vs false, NOT bitwise (FMA contraction differs between the vector and scalar loops): the key must take
# effect and the two restart.bin agree to 1e-12 absolute.
# A-071: these two rounding-level checks (A-034, A-042) run with momentum.tendency_fp32=false. Since that key became default, FP32
# tendencies round a 1e-16 change up to whole FP32 ulps of the increments (CI on #213: wale np 1 2.7e-12, reductions np 4 2.4e-10),
# as mg_precision=double already does for the mixed multigrid below; the FP32 path is judged by the golden v9 cases and the gates.
#   bash tests/restart_test.sh
# Env (set by ctest, same as run_tests.sh): BIN (folder with channel395), GRID, OUT_DIR, MPIRUN, MPIRUN_FLAGS
set -u
here=$(cd "$(dirname "$0")/.." && pwd)
cd "$here" || exit 1
. tests/mpiflags.sh   # A-066 (F1): MPIRUN_FLAGS for this launcher
out=${OUT_DIR:-build/out}/restart
G=${GRID:-case/grid.dat}
bin=${BIN:-./build}/channel395
fail=0
# A-061 (A7): the extrapolated guess's first two steps
for n in 1 4; do
  d=$out/np$n-guess; rm -rf "$d"
  for g in previous extrapolated; do for s in 2 3; do
    mkdir -p "$d/$g-$s"
    timeout 300 ${MPIRUN:-mpirun} -n "$n" ${MPIRUN_FLAGS:---map-by :OVERSUBSCRIBE} "$bin" -grid "$G" -steps "$s" -save "$s" -stats 1000 \
      -log "$s" -out "$d/$g-$s" -init laminar --set time.pressure_stages=last --set time.pressure_guess=$g >"$d/$g-$s/stdout.txt" 2>&1 ||
      echo "run $g-$s failed (see $d/$g-$s/stdout.txt)"
  done; done
  if cmp -s "$d/previous-2/restart.bin" "$d/extrapolated-2/restart.bin" && ! cmp -s "$d/previous-3/restart.bin" "$d/extrapolated-3/restart.bin"; then
    printf 'PASS  guess-extrapolated-start ranks=%-2s (2 steps == previous, bitwise; 3 steps differ)\n' "$n"
  else
    printf 'FAIL  guess-extrapolated-start ranks=%-2s (2 steps must equal previous, 3 must differ: %s)\n' "$n" "$d"
    fail=1
  fi
done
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
    timeout 300 ${MPIRUN:-mpirun} -n "$n" ${MPIRUN_FLAGS} "$bin" -grid "$G" \
      -steps "$s" -save "$s" -stats 1000 -log "$s" -out "$o" "${extra[@]}" "$@" >"$o/stdout.txt" 2>&1
  }
  run "$d/full" 20 -init laminar && run "$d/half" 10 -init laminar &&
    run "$d/resumed" 10 -init "restart:$d/half/restart.bin"
  rc=$?
  dt=$(awk 'NR==1{print $3}' "$d/full/restart.txt" 2>/dev/null)   # line 1: time, steps, dt (then the A-056 header)
  if [ $rc -ne 0 ]; then
    printf 'FAIL  restart-%-13s ranks=%-2s (a run failed, rc=%s; see %s/*/stdout.txt)\n' "$mode" "$n" "$rc" "$d"
    fail=1
  elif [[ "$mode" == *adaptive ]] && awk -v x="$dt" 'BEGIN{exit !(x == 0.3)}'; then
    printf 'FAIL  restart-%-13s ranks=%-2s (dt stayed at the first-step 0.3: adaptive dt not active)\n' "$mode" "$n"
    fail=1
  elif cmp -s "$d/full/restart.bin" "$d/resumed/restart.bin" &&
       [ "$(cat "$d/full/restart.txt")" = "$(cat "$d/resumed/restart.txt")" ]; then
    printf 'PASS  restart-%-13s ranks=%-2s (20 steps == 10 + restart + 10, bitwise; time, steps, dt: %s)\n' "$mode" "$n" \
      "$(head -n 1 "$d/full/restart.txt")"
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
    timeout 300 ${MPIRUN:-mpirun} -n "$n" ${MPIRUN_FLAGS} "$bin" -grid "$G" -steps 12 -save 12 \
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
    timeout 300 ${MPIRUN:-mpirun} -n "$n" ${MPIRUN_FLAGS} "$bin" -grid "$G" -steps 12 -save 12 \
      -stats 1000 -log 12 -out "$d/$f" -init laminar --set momentum.tendency_fp32=false --set sgs.wale_simd=$v >"$d/$f/stdout.txt" 2>&1 || ok=0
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
    timeout 300 ${MPIRUN:-mpirun} -n "$n" ${MPIRUN_FLAGS} "$bin" -grid "$G" -steps 12 -save 12 \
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
# A-042: poisson.reductions_fused (multigrid, flow-rate forcing): the bulk sum rides on the solver's last all-reduce. Not bitwise (the
# bulk is summed from u before the projection's correction, whose periodic-x gradient sums to 0 only up to rounding), so: the key takes
# effect, the two restart.bin agree to 1e-12 absolute after 12 steps from laminar, and all-reduces per step drop by exactly one per
# projection (3 with a projection per stage, 1 with time.pressure_stages=last). The multigrid runs in FP64 here (mg_precision double):
# with the mixed default, a 1e-16 change in the bulk flips FP32 roundings in the cycles and the runs part by ~1e-11 after 12 steps
# (lab-2 job 376c: FP64 2e-15, mixed 6e-12 to 2.4e-11), which hides a real error less well; the mixed path is judged by the accuracy gates.
for c in 1:mg:3 4:mg:3 4:mg-last:1; do
  IFS=: read -r n sv want <<< "$c"
  d=$out/red-np$n-$sv
  rm -rf "$d"
  mkdir -p "$d/on" "$d/off"
  extra=(--set poisson.solver=mg --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=double
         --set momentum.tendency_fp32=false)   # A-071: FP64 tendencies, as the multigrid's FP64 (header)
  [[ "$sv" == *last ]] && extra+=(--set time.pressure_stages=last --set time.pressure_guess=previous)
  ok=1
  for f in on off; do
    v=true; [ "$f" = off ] && v=false
    # shellcheck disable=SC2086
    timeout 300 ${MPIRUN:-mpirun} -n "$n" ${MPIRUN_FLAGS} "$bin" -grid "$G" -steps 12 -save 12 \
      -stats 1000 -log 12 -out "$d/$f" -init laminar "${extra[@]}" --set poisson.reductions_fused=$v >"$d/$f/stdout.txt" 2>&1 || ok=0
  done
  if [ $ok -eq 0 ]; then
    printf 'FAIL  reductions-fused-%-7s ranks=%-2s (a run failed; see %s/*/stdout.txt)\n' "$sv" "$n" "$d"
    fail=1
  elif ! grep -q "Reductions: the flow-rate bulk rides" "$d/on/stdout.txt" || grep -q "Reductions: the flow-rate bulk rides" "$d/off/stdout.txt"; then
    printf 'FAIL  reductions-fused-%-7s ranks=%-2s (the key did not take effect)\n' "$sv" "$n"
    fail=1
  else
    res=$(python3 - "$d/on" "$d/off" "$want" <<'PY'
import json, sys
from array import array
a, b = array("d"), array("d")
a.frombytes(open(sys.argv[1] + "/restart.bin", "rb").read())
b.frombytes(open(sys.argv[2] + "/restart.bin", "rb").read())
diff = max(abs(x - y) for x, y in zip(a, b)) if len(a) == len(b) and a else float("inf")
r = [json.load(open(x + "/run.json"))["results"]["allreduces_per_step"] for x in sys.argv[1:3]]
ok = diff <= 1e-12 and abs((r[1] - r[0]) - float(sys.argv[3])) < 1e-9
print(("ok" if ok else "bad") + f" max |diff| {diff:.1e}, all-reduces per step {r[1]:g} -> {r[0]:g}")
PY
)
    if [[ "$res" == ok* ]]; then
      printf 'PASS  reductions-fused-%-7s ranks=%-2s (fused vs separate after 12 steps: %s <= 1e-12; -%s per step)\n' "$sv" "$n" "${res#ok }" "$want"
    else
      printf 'FAIL  reductions-fused-%-7s ranks=%-2s (%s; want <= 1e-12 and -%s per step: %s/on vs %s/off)\n' "$sv" "$n" "${res#bad }" "$want" "$d" "$d"
      fail=1
    fi
  fi
done
# A-042 (orch's review): a restart with the scorecard's multigrid keys (v7: guess zero, 2 fixed V-cycles, the MIXED default precision,
# adaptive dt) is exact, with poisson.reductions_fused on and off: 20 steps == 10 + restart + 10, bitwise. The fused bulk is summed and
# used within one stage (its fresh flag is reset at every stage), so no reduction result crosses a step boundary.
for n in 1 4; do
 for v in false true; do
  d=$out/mgrestart-np$n-fused-$v
  rm -rf "$d"
  mkdir -p "$d/full" "$d/half" "$d/resumed"
  mgrun() {  # mgrun <outdir> <steps> [more options]
    local o=$1 s=$2; shift 2
    # shellcheck disable=SC2086
    timeout 300 ${MPIRUN:-mpirun} -n "$n" ${MPIRUN_FLAGS} "$bin" -grid "$G" -steps "$s" -save "$s" \
      -stats 1000 -log "$s" -out "$o" --set time.cfl=1 --set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 \
      --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set poisson.reductions_fused=$v "$@" >"$o/stdout.txt" 2>&1
  }
  mgrun "$d/full" 20 -init laminar && mgrun "$d/half" 10 -init laminar && mgrun "$d/resumed" 10 -init "restart:$d/half/restart.bin"
  rc=$?
  if [ $rc -ne 0 ]; then
    printf 'FAIL  restart-mg-fused-%-5s ranks=%-2s (a run failed, rc=%s; see %s/*/stdout.txt)\n' "$v" "$n" "$rc" "$d"
    fail=1
  elif [ "$v" = true ] && ! grep -q "Reductions: the flow-rate bulk rides" "$d/resumed/stdout.txt"; then
    printf 'FAIL  restart-mg-fused-%-5s ranks=%-2s (the key did not take effect)\n' "$v" "$n"
    fail=1
  elif cmp -s "$d/full/restart.bin" "$d/resumed/restart.bin" &&
       [ "$(cat "$d/full/restart.txt")" = "$(cat "$d/resumed/restart.txt")" ]; then
    printf 'PASS  restart-mg-fused-%-5s ranks=%-2s (v7 multigrid keys, mixed: 20 steps == 10 + restart + 10, bitwise)\n' "$v" "$n"
  else
    printf 'FAIL  restart-mg-fused-%-5s ranks=%-2s (restart.bin or restart.txt differ: %s/full vs %s/resumed)\n' "$v" "$n" "$d" "$d"
    fail=1
  fi
 done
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
    timeout 300 ${MPIRUN:-mpirun} -n "$n" ${MPIRUN_FLAGS} "$bin" -grid "$G" -steps 12 -save 12 \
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

#!/usr/bin/env bash
# Scorecard performance evidence for channel395 on ONE machine (T-018; ADR-0005 cost rules, ADR-0007 gates).
# Times our solver and pimpleFoam at the spec sizes (bench/eval/spec.json performance.sizes: the domain replicated in x and z),
# np 1,2,4 by default, 5 repeats per point, plain timing (no LD_PRELOAD). Run it on the scorecard machine (ADR-0007 C.6),
# on an idle machine (it refuses to start if the 1-minute load is >= START_LOAD_MAX, default 1.0).
#
#   bench/perf_channel395.sh MACHINE [SIZES]        e.g.  bench/perf_channel395.sh aniruddh-laptop "stock x4 x16"
#
# MACHINE is the stem of bench/machines/<MACHINE>.md. Env knobs:
#   NPS        rank counts (default 1,2,4: physical cores only; on a hybrid CPU these must be P-cores, see PIN)
#   REPEATS    repeats per point (default 5 = spec min_repeats)
#   PIN        mpirun mapping flags for both codes (default --bind-to core --map-by core; check with --report-bindings that
#              they land on distinct physical (P-)cores; aniruddh-laptop: core ids 0-3 are the P-cores, so the default is right)
#   BUILD      our build directory (default results/build-perf-<MACHINE>; configured and built here, Release, -march=native)
#   MESH       our cells per stock box, NXxNYxNZ (default 40x50x60, T-017). Another mesh writes to perf-<MACHINE>-m<MESH> and its
#              ours slugs end in -m<MESH>, so records of different meshes never mix (O-014: 60x76x90 passes the refinement gate
#              B.3b, 40x50x60 does not). The y stretching ratio is make_grid.py's default (10.7028) for every mesh
#   DIMS       our process grid, passed as --set run.dims=DIMS (default mpi = MPI_Dims_create, the grid of every record before
#              A-003). Set it to the best grid of the machine's A-003 sweep; the scorecard never relies on the model's auto
#              default, whose network constants describe a cluster, not one node's shared memory (orch, PR #40)
#   OURS_SET   extra keys for our solver only, e.g. "--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=1e-1"
#              (scorecard v3, A-014): the timed runs must use the accuracy run's keys
#   VARIANT    a tag for a non-default OURS_SET (e.g. mg): appended to the output folder and to our slugs (perf-ours-<size>-m<MESH>-<VARIANT>),
#              so records of different solver settings never mix; required when OURS_SET is set (the script refuses otherwise)
#   OURS_STEPS our steps per run by size, e.g. "stock=1750 x4=535 x16=260" (default: the counts in the size table below, set for
#              60x76x90 boxes). A smaller box needs more steps for the same run length (>= ~10 s at np 4, >= ~15 s at np 1);
#              scorecard v7 (A-036, 40x50x48) uses the table's counts x 410400/96000, i.e. the same cell-steps per run. Each record's
#              command line states its step count
#   OF_STEPS   pimpleFoam's steps per run by size, e.g. "x16=100" (default: the size table below, 420 / 45 / 25). Like OURS_STEPS,
#              for runs at many ranks, which the defaults make too short (A-068, host6 at np 16-18). Each record's command line
#              states its step count
#   OF_TIMING_HYGIENE  1 (default since the external review, 2026-12-13) | 0: passed to run_baseline.sh. 1 times pimpleFoam without the
#              tutorial's function objects (fieldAverage1), with runTimeModifiable false and the log to a file (no tee), as ours runs
#              with -stats/-log 1e9; 0 is the stock tutorial as timed for scorecards v0-v8. The command, the question and each run's
#              of_hygiene (record.json points[].median_run) state the mode
#   COOL_C     thermal precondition before EVERY timed series of BOTH codes (bench/thermal.sh): wait until the CPU package is
#              <= COOL_C degrees C (default 50; 0 = off). Orch 2026-12-13 11:44 UTC, after scorecard v7 r0 failed the spread rule
#              under package throttling. A node without a package sensor does not wait, and logs n/a
#   COOL_WAIT  the longest wait in s (default 600); on timeout the series runs anyway and the state line says TIMEOUT
#   COOL_EACH=1  also before EVERY timed repeat of both codes (run_scaling.py --pre-repeat, bench/cool_repeat.sh): wait for the
#              package <= COOL_C and the 1-min load < LOAD_MAX (default 1.0, at most LOAD_WAIT s, default 600), then log the
#              repeat's start state to its run folder's clocks.txt. Default 0 (off): per-series cool-down only, as scorecards v7-v9.
#              Aniruddh via orch, 2026-12-14 06:16 UTC (v9 attempt 2): back-to-back repeats drift as the package warms and the
#              power budget drains (PL1 65 W / 28 s on the labs), so a cool-down only at a series' start does not hold the state
#   PRE_BURN=S  instead of COOL_EACH: load the run's cores with the triad (ch395 --mode triad, BURN_BIN default $BUILD/ch395) for S s
#              immediately before EVERY timed repeat of both codes (bench/pre_burn.sh), so each run starts from the same warm state.
#              The triad is memory-bound and does not drain the turbo budget: on lab-4 (stock np 4) the runs stayed near 4.9 GHz, not
#              at the power-limited ~4.6 GHz (record v9a2-phasea-power-lab-12900k-4). Default 0 (off)
#   RUN_PREFIX  a command prefix for every timed run of both codes, inherited by mpirun and the ranks: e.g. "python3 bench/nothp.py"
#              (transparent huge pages off for the process tree) or "setarch x86_64 -R" (address randomisation off). Default empty
#   SAMPLE=1   run every timed repeat under bench/sample_run.sh: package C, the ranks' MHz, AnonHugePages and the stack address every
#              0.5 s to the run folder's samples.txt (A-059's diagnostics). Default 0
#   Every series logs its machine state before and after (load, governor, mean MHz of the cores used, package C, package throttle
#   count) to <out>/state.txt and to its record as record/state.txt
#   RECORD=1   push every record to coord (collab.py run add), and again after its series' end line (the same slug replaces it;
#              a series that crosses 00:00 UTC leaves its start-only push under the earlier date, and the scorecard reads the local record)
#   OF_ONLY=1 / OURS_ONLY=1   time one code only
#   START_LOAD_MAX  the 1-minute load below which the script starts (default 1.0). Raise it only on a shared node whose other users
#              hold a known steady load (host6: another user's service alone holds ~1.4, A-068); state the value in the run's
#              pre-registration, and run with SAMPLE=1 so every repeat logs its co-tenant load (bench/cotenant.py)
#
# Our solver runs the scorecard settings: MESH cells per stock box (default 40x50x60, T-017), adaptive dt time.cfl = 1.0 (A-007),
# FFTW measure with a wisdom file per (size, np) made by an untimed run first (A-002). It starts laminar: its cost per step does
# not depend on the flow (direct Poisson solver), but its adaptive dt does, so the manifest takes dt.ours from the accuracy
# run (score.py "dt" override), not from these short runs. pimpleFoam starts from the stock turbulent field, tiled for x4
# and x16 (run_baseline.sh SIZE, tile_case.py), because its pressure iterations depend on the flow; its dt is the stock 0.2 (A-009).
#
# Output: results/bench/perf-<MACHINE>/<code>-<size>/record/record.json (+ bindings.txt, the pinning evidence), and a manifest
# fragment for bench/score.py
# (results/bench/perf-<MACHINE>/manifest-perf.json).
set -u
main() {
  local ROOT
  ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
  cd "$ROOT" || exit 1
  . bench/thermal.sh
  local MACHINE=${1:?usage: bench/perf_channel395.sh MACHINE [SIZES]} SIZES=${2:-stock x4 x16}
  [ -f "bench/machines/$MACHINE.md" ] || { echo "no bench/machines/$MACHINE.md (copy TEMPLATE.md first)"; return 2; }
  local MESH=${MESH:-40x50x60} MSUF="" NX NY NZ
  IFS=x read -r NX NY NZ <<< "$MESH"
  [[ "$MESH" =~ ^[0-9]+x[0-9]+x[0-9]+$ ]] || { echo "MESH must be NXxNYxNZ, e.g. 60x76x90 (got '$MESH')"; return 2; }
  [ "$MESH" = 40x50x60 ] || MSUF="-m$MESH"
  if [ -n "${OURS_SET:-}" ] && [ -z "${VARIANT:-}" ]; then   # else the timings would land under the default slugs (orch, #70)
    echo "OURS_SET is set but VARIANT is empty: refusing (set VARIANT=<tag>, e.g. mg, so these records get their own folder and slugs)"
    return 2
  fi
  local load
  load=$(cut -d' ' -f1 /proc/loadavg)
  if python3 -c "import sys; sys.exit(0 if float('$load') < float('${START_LOAD_MAX:-1.0}') else 1)"; then :; else
    echo "machine busy (1-min load $load >= ${START_LOAD_MAX:-1.0}): benchmark deferred"; return 3
  fi
  local NPS=${NPS:-1,2,4} REPEATS=${REPEATS:-5} PIN=${PIN:---bind-to core --map-by core} DIMS=${DIMS:-mpi}
  local COOL_C=${COOL_C:-50} COOL_WAIT=${COOL_WAIT:-600}
  [[ "$COOL_C" =~ ^[0-9]+$ && "$COOL_WAIT" =~ ^[0-9]+$ ]] || { echo "COOL_C and COOL_WAIT must be whole numbers (got '$COOL_C', '$COOL_WAIT')"; return 2; }
  local VSUF=${VARIANT:+-$VARIANT} OURS_STEPS=${OURS_STEPS:-} OF_STEPS=${OF_STEPS:-} kv
  for kv in $OURS_STEPS; do   # validate before anything runs
    [[ "$kv" =~ ^(stock|x4|x16)=[1-9][0-9]*$ ]] || { echo "OURS_STEPS entries must be size=N with size stock, x4 or x16 (got '$kv')"; return 2; }
  done
  for kv in $OF_STEPS; do
    [[ "$kv" =~ ^(stock|x4|x16)=[1-9][0-9]*$ ]] || { echo "OF_STEPS entries must be size=N with size stock, x4 or x16 (got '$kv')"; return 2; }
  done
  local BUILD=${BUILD:-results/build-perf-$MACHINE} OUT=results/bench/perf-$MACHINE$MSUF$VSUF REC=() PRE=()
  [ "${RECORD:-0}" = 1 ] && REC=(--record)
  mkdir -p "$OUT/grids" "$OUT/wisdom"
  echo "== perf_channel395 $MACHINE mesh $MESH per box, run.dims $DIMS, ours ${OURS_SET:-(defaults)}${OURS_STEPS:+, ours steps [$OURS_STEPS]}${OF_STEPS:+, OF steps [$OF_STEPS]}, sizes [$SIZES] np $NPS x$REPEATS, cool-down $([ "$COOL_C" = 0 ] && echo off || echo "<= $COOL_C C (max ${COOL_WAIT} s)$([ "${COOL_EACH:-0}" = 1 ] && echo ", before every repeat, load < ${LOAD_MAX:-1.0}")")  start $(date -u +%FT%TZ) load $load" \
       "governor $(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>/dev/null || echo n/a)"
  if [ "${OF_ONLY:-0}" != 1 ]; then
    cmake -S solvers/channel395 -B "$BUILD" -DCMAKE_BUILD_TYPE=Release > "$OUT/build.log" 2>&1 &&
      cmake --build "$BUILD" -j > "$OUT/build.log" 2>&1 || { echo "build failed: $OUT/build.log"; return 1; }
  fi
  # Pinning evidence (orch's review of #23): Open MPI's --report-bindings for every np with the same PIN flags, saved into every
  # record as record/bindings.txt, so the cores used on each machine are on record, not assumed. Check that each rank sits on
  # its own physical core of one type.
  local np_b BIND=$OUT/bindings.txt
  : > "$BIND"
  for np_b in ${NPS//,/ }; do
    # shellcheck disable=SC2086
    { echo "== mpirun -n $np_b $PIN --report-bindings"; mpirun -n "$np_b" $PIN --report-bindings true 2>&1; } >> "$BIND"
  done
  # Thermal precondition + state, the same for every series of both codes (bench/thermal.sh). NCORE = the most cores a series uses.
  local NCORE=0 n_ QC=""
  for n_ in ${NPS//,/ }; do [ "$n_" -gt "$NCORE" ] && NCORE=$n_; done
  if [ "${COOL_EACH:-0}" = 1 ] && [ "${PRE_BURN:-0}" != 0 ]; then echo "COOL_EACH=1 and PRE_BURN are exclusive"; return 2; fi
  [[ "${PRE_BURN:-0}" =~ ^[0-9]+$ ]] || { echo "PRE_BURN must be whole seconds (got '${PRE_BURN:-}')"; return 2; }
  if [ "${PRE_BURN:-0}" != 0 ]; then
    PRE=(--pre-repeat "PRE_BURN=$PRE_BURN BURN_BIN=${BURN_BIN:-$BUILD/ch395} PIN='$PIN' bash bench/pre_burn.sh {np} $NCORE")
    QC="$QC; pre-run burn ${PRE_BURN} s (triad on the run's cores) before every repeat (PRE_BURN)"
  fi
  local WRAP="${RUN_PREFIX:-}"
  [ "${SAMPLE:-0}" = 1 ] && WRAP="bash bench/sample_run.sh {out} -- $WRAP"
  [ -n "${RUN_PREFIX:-}" ] && QC="$QC; run prefix '$RUN_PREFIX'"
  if [ "${COOL_EACH:-0}" = 1 ]; then
    PRE=(--pre-repeat "COOL_C=$COOL_C COOL_WAIT=$COOL_WAIT LOAD_MAX=${LOAD_MAX:-1.0} LOAD_WAIT=${LOAD_WAIT:-600} bash bench/cool_repeat.sh $NCORE")
    QC="$QC; per-repeat cool-down <= $COOL_C C and load < ${LOAD_MAX:-1.0} (COOL_EACH=1)"
  fi
  : > "$OUT/state.txt"
  # $1 = series tag (ours-<size> / of-<size>), $2 = its record dir, $3 (postcond) = its record slug. The start lines go into the
  # record BEFORE the series, so run_scaling.py's RECORD=1 push carries them; the end line follows in <out>/state.txt and the
  # local record, and with RECORD=1 postcond pushes the record again under the same slug, so coord's copy has it too (orch, #131).
  precond() {
    local rc=0 t0=$SECONDS msg
    : > "$2/state.txt"
    if [ "$COOL_C" != 0 ]; then
      thermal_wait "$COOL_C" "$COOL_WAIT" || rc=$?
      case $rc in 0) msg="cool-down <= $COOL_C C: ok after $((SECONDS - t0)) s" ;; 1) msg="cool-down <= $COOL_C C: TIMEOUT after $COOL_WAIT s, series runs anyway" ;;
                  *) msg="cool-down: no package sensor, no wait" ;; esac
      echo "$msg ($1)" | tee -a "$OUT/state.txt" "$2/state.txt"
    fi
    thermal_state "$1-start" "$NCORE" | tee -a "$OUT/state.txt" "$2/state.txt"
  }
  postcond() {
    thermal_state "$1-end" "$NCORE" | tee -a "$OUT/state.txt" "$2/state.txt"
    if [ "${RECORD:-0}" = 1 ]; then python3 tools/collab.py run add "$2" --slug "$3" 2>&1 | tail -n 1; fi
  }
  local size ax az steps_ours steps_of
  for size in $SIZES; do
    case $size in
      stock) ax=1 az=1 steps_ours=410 steps_of=420 ;;   # >= ~10 s per np-4 run (O-014): at 105 steps pimpleFoam's np-4 run took 3 s on
      #   aniruddh-lab-12900k, shorter than thermald's power-limit swings, and failed the spread gate twice (8.3 %, 7.7 %) with
      #   medians 0.4 % apart. Same rule for both codes; each record's command line states its step count
      x4) ax=2 az=2 steps_ours=125 steps_of=45 ;;   # >= ~15 s per np-1 run: shorter runs let one OS blip break the 5 % spread gate
      x16) ax=4 az=4 steps_ours=60 steps_of=25 ;;
      *) echo "unknown size $size"; return 2 ;;
    esac
    for kv in $OURS_STEPS; do [ "${kv%%=*}" = "$size" ] && steps_ours=${kv#*=}; done
    for kv in $OF_STEPS; do [ "${kv%%=*}" = "$size" ] && steps_of=${kv#*=}; done
    if [ "${OF_ONLY:-0}" != 1 ]; then
      local G=$OUT/grids/ours-$size.dat
      python3 solvers/channel395/tools/make_grid.py --nx $((NX * ax)) --ny "$NY" --nz $((NZ * az)) \
        --lx $((4 * ax)) --lz $((2 * az)) -o "$G" > /dev/null
      local base="-grid $G -init laminar --set time.cfl=1.0 --set run.dims=$DIMS ${OURS_SET:-} -save 1000000000 -stats 1000000000 -log 1000000000 -warmup 5"
      local np
      for np in ${NPS//,/ }; do    # wisdom once per (size, np): untimed
        local W=$OUT/wisdom/ours-$size-np$np.txt
        # shellcheck disable=SC2086
        [ -s "$W" ] || OMP_NUM_THREADS=1 mpirun -n "$np" $PIN "$BUILD/channel395" $base -steps 6 --set poisson.fftw_plan=measure \
          --set "poisson.fftw_wisdom=$W" -out "$OUT/wisdom/run-$size-np$np" > "$OUT/wisdom/run-$size-np$np.stdout" 2>&1
      done
      mkdir -p "$OUT/ours-$size/record" && cp "$BIND" "$OUT/ours-$size/record/bindings.txt"
      precond "ours-$size" "$OUT/ours-$size/record"
      echo "-- ours $size $(date -u +%T) load $(cut -d' ' -f1 /proc/loadavg)"
      python3 bench/run_scaling.py --machine "$MACHINE" --slug "perf-ours-$size$MSUF$VSUF" --np "$NPS" --threads 1 --repeats "$REPEATS" \
        --question "T-018: our solver's time per step at $size ($MESH per box, run.dims $DIMS, time.cfl 1.0, FFTW measure+wisdom${OURS_SET:+, $OURS_SET}$QC), $MACHINE" \
        --outdir "$OUT/ours-$size" "${REC[@]}" "${PRE[@]}" \
        --cmd "$WRAP mpirun -n {np} $PIN $BUILD/channel395 $base -steps $steps_ours --set poisson.fftw_plan=measure --set poisson.fftw_wisdom=$OUT/wisdom/ours-$size-np{np}.txt -out {out}" \
        2>&1 | tail -n 5
      postcond "ours-$size" "$OUT/ours-$size/record" "perf-ours-$size$MSUF$VSUF"
    fi
    if [ "${OURS_ONLY:-0}" != 1 ]; then
      mkdir -p "$OUT/of-$size/record" && cp "$BIND" "$OUT/of-$size/record/bindings.txt"
      precond "of-$size" "$OUT/of-$size/record"
      echo "-- openfoam $size $(date -u +%T) load $(cut -d' ' -f1 /proc/loadavg)"
      python3 bench/run_scaling.py --parser openfoam --warmup 5 --machine "$MACHINE" --slug "perf-of-$size" --np "$NPS" --threads 1 \
        --repeats "$REPEATS" --outdir "$OUT/of-$size" "${REC[@]}" "${PRE[@]}" \
        --question "T-018: pimpleFoam (stock numerics, dt 0.2, tiled turbulent start; timing hygiene ${OF_TIMING_HYGIENE:-1}$QC) time per step at $size, $MACHINE" \
        --cmd "OF_TIMING_HYGIENE=${OF_TIMING_HYGIENE:-1} SIZE=$size MPIRUN_FLAGS='$PIN' $WRAP cases/channel395/openfoam/run_baseline.sh {np} $steps_of perf-$size" 2>&1 | tail -n 5
      postcond "of-$size" "$OUT/of-$size/record" "perf-of-$size"
    fi
  done
  python3 - "$OUT" "$MACHINE" "$SIZES" <<'PY'
import json, sys
from pathlib import Path
out, mach, sizes = Path(sys.argv[1]), sys.argv[2], sys.argv[3].split()
perf = {code: {s: [str(out / f"{tag}-{s}/record/record.json")] for s in sizes if (out / f"{tag}-{s}/record/record.json").exists()}
        for code, tag in (("ours", "ours"), ("openfoam", "of"))}
frag = {"_doc": f"perf records of {mach}; merge the lists of every machine into one manifest. dt.ours = results.dt of the accuracy run",
        "perf": perf}
(out / "manifest-perf.json").write_text(json.dumps(frag, indent=1) + "\n")
print(f"manifest fragment: {out / 'manifest-perf.json'}")
PY
  echo "== done $(date -u +%FT%TZ) load $(cut -d' ' -f1-3 /proc/loadavg)"
}
main "$@"; exit

#!/usr/bin/env bash
# Run the milestone tests headless on several rank counts and process grids.
# Output per run: build/out/<label>.log; this prints one line per run.
#   bash tests/run_tests.sh [filter]     e.g. "m3" runs only labels containing m3
# Env (set by ctest): BIN (test binaries), GRID (channel395 grid file), OUT_DIR, MPIRUN, MPIRUN_FLAGS
set -u
here=$(cd "$(dirname "$0")/.." && pwd)
cd "$here" || exit 1
. tests/mpiflags.sh   # A-066 (F1): MPIRUN_FLAGS for this launcher
out=${OUT_DIR:-build/out}
mkdir -p "$out"
filter=${1:-}

# Small test grids (M3).
python3 tools/make_grid.py --nx 4 --ny 16 --nz 4 --ratio 2 -o $out/grid_lam16.dat >/dev/null
python3 tools/make_grid.py --nx 4 --ny 32 --nz 4 --ratio 2 -o $out/grid_lam32.dat >/dev/null
python3 tools/make_grid.py --nx 16 --ny 16 --nz 16 --ratio 1 -o $out/grid_uni16.dat >/dev/null
# The case's own y grading (10.7028): energy conservation must hold on graded grids too (A-001).
python3 tools/make_grid.py --nx 16 --ny 16 --nz 16 --ratio 10.7028 -o $out/grid_gr16.dat >/dev/null
# The scorecard mesh (A-012: multigrid vs FFT on its anisotropy, dx = 3 dz).
python3 tools/make_grid.py --nx 60 --ny 76 --nz 90 -o $out/grid_60x76x90.dat >/dev/null
G=${GRID:-case/grid.dat}

# label         ranks  command and arguments (OUT = the output folder)
runs=(
  "m1-1         1 test_m1 $G OUT 0,0,0"
  "m1-2         2 test_m1 $G OUT 0,0,0"
  "m1-3         3 test_m1 $G OUT 0,0,0"
  "m1-4         4 test_m1 $G OUT 0,0,0"
  "m1-4y        4 test_m1 $G OUT 1,4,1"
  "m1-6         6 test_m1 $G OUT 0,0,0"
  "m1-8         8 test_m1 $G OUT 0,0,0"
  "m1-8x        8 test_m1 $G OUT 8,1,1"
  "m2-1         1 test_m2 $G 1,1,1"
  "m2-2y        2 test_m2 $G 1,2,1"
  "m2-2z        2 test_m2 $G 1,1,2"
  "m2-4         4 test_m2 $G 1,2,2"
  "m2-3y        3 test_m2 $G 1,3,1"
  "m2-6         6 test_m2 $G 1,3,2"
  "m2-6b        6 test_m2 $G 1,2,3"
  "m2-8         8 test_m2 $G 1,4,2"
  "m2-8b        8 test_m2 $G 1,2,4"
  "m2-mg-1      1 test_mg $G 1,1,1"
  "m2-mg-2      2 test_mg $G 1,1,2"
  "m2-mg-3      3 test_mg $G 1,1,3"
  "m2-mg-6      6 test_mg $G 1,1,6"
  "m2-mg90-1    1 test_mg OUT/grid_60x76x90.dat 1,1,1"
  "m2-mg90-5    5 test_mg OUT/grid_60x76x90.dat 1,1,5"
  "m2-mgxz-4    4 test_mg $G 2,1,2"
  "m2-mgxz-6    6 test_mg $G 2,1,3"
  "m2-mgxz-8    8 test_mg $G 4,1,2"
  "m2-mg90xz-6  6 test_mg OUT/grid_60x76x90.dat 2,1,3"
  "m3-proj-1    1 test_m3 proj $G 1,1,1"
  "m3-proj-4    4 test_m3 proj $G 1,2,2"
  "m3-proj-8    8 test_m3 proj $G 1,4,2"
  "m3-cfl-1     1 test_m3 cfl $G 1,1,1"
  "m3-cfl-4     4 test_m3 cfl $G 1,2,2"
  "m3-lam-1     1 test_m3 laminar OUT/grid_lam16.dat OUT/grid_lam32.dat 1,1,1"
  "m3-lam-4     4 test_m3 laminar OUT/grid_lam16.dat OUT/grid_lam32.dat 1,2,2"
  "m3-inv-1     1 test_m3 inviscid OUT/grid_uni16.dat 1,1,1"
  "m3-inv-4     4 test_m3 inviscid OUT/grid_uni16.dat 1,2,2"
  "m3-inv-g-1   1 test_m3 inviscid OUT/grid_gr16.dat 1,1,1"
  "m3-inv-g-4   4 test_m3 inviscid OUT/grid_gr16.dat 1,2,2"
  "m3-dec-1     1 test_m3 decomp $G 1,1,1 OUT 1"
  "m3-dec-2y    2 test_m3 decomp $G 1,2,1 OUT 2y"
  "m3-dec-2z    2 test_m3 decomp $G 1,1,2 OUT 2z"
  "m3-dec-4     4 test_m3 decomp $G 1,2,2 OUT 4"
  "m3-dec-6     6 test_m3 decomp $G 1,3,2 OUT 6"
  "m3-dec-8     8 test_m3 decomp $G 1,2,4 OUT 8"
  "m3-lastp-1   1 test_m3 last $G 1,1,1 OUT last-previous-1 previous"
  "m3-lastp-4   4 test_m3 last $G 1,2,2 OUT last-previous-4 previous"
  "m3-laste-1   1 test_m3 last $G 1,1,1 OUT last-extrapolated-1 extrapolated"
  "m3-laste-4   4 test_m3 last $G 1,2,2 OUT last-extrapolated-4 extrapolated"
  "m3-lastz-1   1 test_m3 last $G 1,1,1 OUT last-zero-1 zero"
  "m3-lastz-4   4 test_m3 last $G 1,2,2 OUT last-zero-4 zero"
  "m4-wale-1    1 test_m4 wale $G 1,1,1"
  "m4-wale-4    4 test_m4 wale $G 1,2,2"
  "m4-wale-8    8 test_m4 wale $G 1,4,2"
  "m4-dles-1    1 test_m3 decomp $G 1,1,1 OUT les1 les"
  "m4-dles-2y   2 test_m3 decomp $G 1,2,1 OUT les2y les"
  "m4-dles-4    4 test_m3 decomp $G 1,2,2 OUT les4 les"
  "m4-dles-6    6 test_m3 decomp $G 1,3,2 OUT les6 les"
  "m4-dles-8    8 test_m3 decomp $G 1,2,4 OUT les8 les"
  "m3-drcp-1    1 test_m3 decomp $G 1,1,1 OUT recip1 recip"
  "m3-drcp-4    4 test_m3 decomp $G 1,2,2 OUT recip4 recip"
  "m4-drcp-4    4 test_m3 decomp $G 1,2,2 OUT reciples4 les recip"
  "m3-dprc-4    4 test_m3 decomp $G 1,2,2 OUT precip4 precip"
  "m3-dprc-mg-4 4 test_m3 decomp $G 2,1,2 OUT precipmg4 precip recip mg"
  "m3-dtf-1     1 test_m3 decomp $G 1,1,1 OUT tf1 tf32"
  "m4-dtf-4     4 test_m3 decomp $G 1,2,2 OUT tfles4 les recip precip tf32"
  "m3-dtf-mg-4  4 test_m3 decomp $G 2,1,2 OUT tfmg4 tf32 recip precip mg"
  "m3-dfu-1     1 test_m3 decomp $G 1,1,1 OUT fu1 fused"
  "m4-dfu-4     4 test_m3 decomp $G 1,2,2 OUT fules4 les recip precip fused"
  "m3-dfu-mg-4  4 test_m3 decomp $G 2,1,2 OUT fumg4 recip mg fused"
  "m4-dftf-4    4 test_m3 decomp $G 1,1,4 OUT futfles4 les recip precip tf32 fused"
  "m3-dxz-1     1 test_m3 decomp $G 1,1,1 OUT xz1 mg"
  "m3-dxz-2     2 test_m3 decomp $G 2,1,1 OUT xz2 mg"
  "m3-dxz-6     6 test_m3 decomp $G 2,1,3 OUT xz6 mg"
  "m3-dxz-8     8 test_m3 decomp $G 4,1,2 OUT xz8 mg"
  "m4-dlxz-6    6 test_m3 decomp $G 2,1,3 OUT lesxz6 les mg"
  "m4-dlxz-8    8 test_m3 decomp $G 4,1,2 OUT lesxz8 les mg"
)
fail=0
for r in "${runs[@]}"; do
  read -r label n cmd args <<<"$r"
  [ -n "$filter" ] && [[ "$label" != *"$filter"* ]] && continue
  log=$out/$label.log
  args=${args//OUT/$out}
  # MPIRUN_FLAGS (tests/mpiflags.sh): with Open MPI, :OVERSUBSCRIBE lets the tests run more ranks than free cores (they are small).
  # timeout: a deadlocked run fails after 300 s instead of hanging the script.
  # shellcheck disable=SC2086
  # shellcheck disable=SC2086
  timeout 300 ${MPIRUN:-mpirun} -n "$n" ${MPIRUN_FLAGS} "${BIN:-./build}/$cmd" $args >"$log" 2>&1
  rc=$?
  info=$(grep -E '^(PASS|FAIL)' "$log" | grep -oE '\([^)]*\)' | head -2 | paste -sd' ')
  if [ $rc -eq 0 ] && grep -q 'ALL PASS' "$log"; then
    printf 'PASS  %-12s ranks=%-2s %s\n' "$label" "$n" "$info"
  else
    printf 'FAIL  %-12s ranks=%-2s (rc=%s, see %s)\n' "$label" "$n" "$rc" "$log"
    fail=1
  fi
done
exit $fail

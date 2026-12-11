#!/usr/bin/env bash
# Strong-scaling series: same case, increasing MPI rank counts.
#
# Usage:  bash bench/run_strong.sh CASE_DIR ["1 2 4"]
# Env:    REPEATS=2        runs per rank count (interleaved, to average out thermal drift)
#         DECOMP=pencil    pencil | slab | scotch
#                          pencil = simple (1 py pz): no split along x, then y x z exactly as
#                          channel395 splits (MPI_Dims_create: 2 -> 1x2x1, 4 -> 1x2x2, 8 -> 1x4x2),
#                          so both codes get identical subdomains (default since 2026-12-11)
#                          slab = simple (N 1 1), split along the flow
#                          scotch: needs OpenFOAM's ThirdParty scotch (not built on this laptop)
#         CORES=p          p = fastest cores only (P-cores on hybrid Intel CPUs) | all
#                          default: p on a hybrid CPU, all otherwise (see notes/04, pitfall 2)
#         BIND=core        core = one rank per core, pinned (serial run pinned with taskset) | none
#         COOLDOWN=15      seconds of sleep between runs (laptops throttle when hot)
#         PRELOAD=path     LD_PRELOAD a library into every rank (e.g. bench/mpicount/libmpicount.so)
#         RESULTS_DIR=...  where the series folder goes (default: results/)
# Loads OpenFOAM by itself if needed (bench/foam_env.sh), so it also runs from zsh.
set -euo pipefail
case_dir=$(cd "${1:?usage: run_strong.sh CASE_DIR [rank list]}" && pwd)
here=$(cd "$(dirname "$0")/.." && pwd)
. "$here/bench/foam_env.sh"
[ -n "${WM_PROJECT_VERSION:-}" ] || { echo "OpenFOAM not found: install it or set FOAM_BASHRC"; exit 1; }

# ---- which cores. lscpu CORE ids = hwloc logical core ids on this laptop (checked
# 2026-12-08 with --report-bindings + taskset); re-check on another machine.
core_mhz=$(lscpu -p=CORE,MAXMHZ | grep -v '^#' | sort -t, -k1,1n -u)
top=$(cut -d, -f2 <<<"$core_mhz" | sort -g | tail -1)
nspeeds=$(cut -d, -f2 <<<"$core_mhz" | sort -u | wc -l)
if [ "$nspeeds" -gt 1 ]; then CORES=${CORES:-p}; else CORES=${CORES:-all}; fi
case $CORES in
  p)   use=$(awk -F, -v t="$top" '$2==t {print $1}' <<<"$core_mhz" | paste -sd,) ;;
  all) use=$(cut -d, -f1 <<<"$core_mhz" | paste -sd,) ;;
  *)   echo "CORES must be p or all"; exit 1 ;;
esac
nuse=$(tr , '\n' <<<"$use" | wc -l)
default_list=$(python3 -c "
p=$nuse; l=[1]
while l[-1]*2<=p: l.append(l[-1]*2)
if l[-1]!=p: l.append(p)
print(' '.join(map(str,l)))")
ranks=${2:-$default_list}
REPEATS=${REPEATS:-2}; DECOMP=${DECOMP:-pencil}; BIND=${BIND:-core}; COOLDOWN=${COOLDOWN:-15}
for n in $ranks; do
  [ "$n" -le "$nuse" ] || { echo "n=$n > $nuse usable cores (CORES=$CORES: $use)"; exit 1; }
done
if [ "$CORES" = p ]; then map=(--map-by "pe-list=$use:ordered"); else map=(--map-by core); fi
first_core=${use%%,*}
serial_cpus=$(lscpu -p=CPU,CORE | grep -v '^#' | awk -F, -v c="$first_core" '$2==c {print $1}' | paste -sd,)
serial_pin=()
[ "$BIND" != none ] && command -v taskset >/dev/null && serial_pin=(taskset -c "$serial_cpus")

out=${RESULTS_DIR:-$here/results}/strong-$(basename "$case_dir")-$(date +%Y%m%d-%H%M%S)
mkdir -p "$out"
bash "$here/bench/sysinfo.sh" "$out/sysinfo.txt" >/dev/null
cp "$case_dir/benchcase.info" "$out/" 2>/dev/null || true
app=$(foamDictionary -entry application -value "$case_dir/system/controlDict")
echo "case=$case_dir app=$app ranks=[$ranks] repeats=$REPEATS decomp=$DECOMP cores=$CORES($use) bind=$BIND" | tee "$out/run.info"

write_decomp() {  # $1 = number of subdomains
  local n=$1 method=simple split
  case $DECOMP in
    pencil) split=$(python3 -c "
n=$n; pz=max(d for d in range(1, int(n**0.5)+1) if n % d == 0)
print(1, n // pz, pz)") ;;
    slab)   split="$n 1 1" ;;
    scotch) method=scotch; split="$n 1 1" ;;
    *)      echo "DECOMP must be pencil, slab or scotch"; exit 1 ;;
  esac
  cat > "$case_dir/system/decomposeParDict" <<EOD
FoamFile { version 2.0; format ascii; class dictionary; object decomposeParDict; }
numberOfSubdomains $n;
method          $method;
simpleCoeffs    { n ($split); delta 0.001; }
coeffs          { n ($split); delta 0.001; }
EOD
}

for rep in $(seq 1 "$REPEATS"); do
  for n in $ranks; do
    log="$out/log.n${n}.r${rep}"
    echo ">> n=$n rep=$rep  ($(date +%H:%M:%S))"
    t0=$(date +%s.%N)
    if [ "$n" = 1 ]; then
      (cd "$case_dir" && rm -rf processor* && "${serial_pin[@]}" $app > "$log" 2>&1)
    else
      write_decomp "$n"
      (cd "$case_dir" && decomposePar -force > "$out/log.decompose.n${n}" 2>&1)
      preload_args=()
      if [ -n "${PRELOAD:-}" ]; then
        mkdir -p "$out/mpicount.n${n}.r${rep}"
        preload_args=(-x "LD_PRELOAD=$PRELOAD" -x "MPICOUNT_DIR=$out/mpicount.n${n}.r${rep}")
      fi
      (cd "$case_dir" && mpirun -np "$n" "${map[@]}" --bind-to "$BIND" --report-bindings \
          "${preload_args[@]}" $app -parallel > "$log" 2> "$log.stderr")
    fi
    t1=$(date +%s.%N)
    python3 -c "print(f'{$t1-$t0:.3f}')" > "$log.wall"
    (cd "$case_dir" && find . -maxdepth 1 -regex './[0-9.e+-]+' ! -name 0 -exec rm -rf {} + 2>/dev/null || true)
    sleep "$COOLDOWN"
  done
done
echo "done -> $out"
echo "next: python3 bench/parse_logs.py $out"

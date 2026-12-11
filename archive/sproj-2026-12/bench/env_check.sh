#!/usr/bin/env bash
# Read-only check that OpenFOAM, MPI and the analysis tools are ready.
# Usage:  bash bench/env_check.sh   (loads OpenFOAM itself via bench/foam_env.sh; FOAM_BASHRC overrides)
set -u
. "$(cd "$(dirname "$0")" && pwd)/foam_env.sh"
ok()   { printf '  [ok]   %s\n' "$*"; }
miss() { printf '  [MISS] %s\n' "$*"; }
note() { printf '  [info] %s\n' "$*"; }

echo "== OpenFOAM"
if [ -n "${WM_PROJECT_VERSION:-}" ]; then
  case "$WM_PROJECT_VERSION" in
    v*) dist="openfoam.com (ESI/OpenCFD)" ;;
    *)  dist="openfoam.org (Foundation)" ;;
  esac
  ok "version $WM_PROJECT_VERSION -> $dist"
  ok "install: ${WM_PROJECT_DIR:-?}"
  note "precision=${WM_PRECISION_OPTION:-?} label=${WM_LABEL_SIZE:-?} build=${WM_COMPILE_OPTION:-?} mpi=${WM_MPLIB:-?} compiler=${WM_COMPILER:-?}"
else
  miss "OpenFOAM not found: not installed yet, or set FOAM_BASHRC=<install>/etc/bashrc"
fi
for t in blockMesh decomposePar foamDictionary mapFields checkMesh; do
  command -v "$t" >/dev/null 2>&1 && ok "$t" || miss "$t"
done
command -v pimpleFoam >/dev/null 2>&1 && ok "pimpleFoam (application solver)"
command -v foamRun    >/dev/null 2>&1 && ok "foamRun (modular solvers, openfoam.org 11+)"
command -v pimpleFoam >/dev/null 2>&1 || command -v foamRun >/dev/null 2>&1 || miss "no solver: neither pimpleFoam nor foamRun"
tut=""
if [ -n "${FOAM_TUTORIALS:-}" ]; then
  tut=$(find "$FOAM_TUTORIALS" -maxdepth 6 -type d \( -name channel395 -o -name periodicPlaneChannel \) 2>/dev/null | head -1)
fi
[ -n "$tut" ] && ok "channel395 tutorial (named periodicPlaneChannel in ESI v2606): $tut" || miss "channel395 tutorial not found under \$FOAM_TUTORIALS"

echo "== MPI"
if command -v mpirun >/dev/null 2>&1; then ok "mpirun: $(mpirun --version 2>&1 | head -1)"; else miss "mpirun"; fi
command -v mpicc >/dev/null 2>&1 && ok "mpicc (needed for bench/mpicount)" || miss "mpicc (needed for bench/mpicount)"

echo "== analysis tools"
for t in python3 gcc make lscpu perf likwid-perfctr likwid-topology likwid-bench; do
  command -v "$t" >/dev/null 2>&1 && ok "$t" || miss "$t"
done
python3 -c "import matplotlib" 2>/dev/null && ok "python matplotlib" || miss "python matplotlib (plots are optional)"

echo "== cores"
if command -v lscpu >/dev/null 2>&1; then
  phys=$(lscpu -p=CORE,SOCKET 2>/dev/null | grep -v '^#' | sort -u | wc -l)
  logi=$(nproc)
  ok "physical cores: $phys, logical CPUs: $logi"
  # hybrid (P/E core) CPUs show different max frequencies per core
  nmax=$(lscpu -e=MAXMHZ 2>/dev/null | tail -n +2 | sort -u | wc -l)
  [ "${nmax:-1}" -gt 1 ] && note "cores have different max clocks -> hybrid P/E CPU; run_strong.sh uses P-cores only by default (CORES=p), see notes/04"
fi
gov=/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor
[ -r "$gov" ] && note "cpufreq governor: $(cat $gov)"

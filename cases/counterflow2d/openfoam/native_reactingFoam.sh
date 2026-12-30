#!/usr/bin/env bash
# reactingFoam from a second OpenFOAM platform built with -O3 -march=native, with its own libraries (light tuning of ADR-0010, O-027).
# blockMesh and decomposePar stay the shipped ones, so only the solver gets the other libraries. Needs the shipped environment loaded.
# How the platform is made: wmake/rules/linux64Gcc/c++OptNative with "c++OPT = -march=native -O3" and "ROUNDING_MATH = -frounding-math" (cOptNative likewise), then
#   . etc/bashrc WM_COMPILE_OPTION=OptNative; wmake libso in every library folder that reactingFoam needs, wmake for reactingFoam; src/OSspecific/POSIX is "wmake libo".
# It does not touch the shipped platform. Check of the results: run record openfoam-native-build.
set -euo pipefail
own=$WM_PROJECT_DIR/platforms/${WM_OPTIONS}Native
[ -x "$own/bin/reactingFoam" ] || { echo "no native platform: $own" >&2; exit 1; }
export LD_LIBRARY_PATH=${LD_LIBRARY_PATH//"/$WM_OPTIONS/"/"/${WM_OPTIONS}Native/"}
exec "$own/bin/reactingFoam" "$@"

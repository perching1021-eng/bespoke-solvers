#!/usr/bin/env bash
# Task A-058 (external review ITEM 2 extension; orch: "-march=native and SPDP OF builds only if lab time allows, separate installs"):
# build openfoam.com v2606 with -march=native as a SEPARATE platform (WM_COMPILE_OPTION=OptNative -> platforms/linux64GccDPInt32OptNative)
# in lab-2's existing source tree, the way the tree's own OptKNL option is defined (wmake/rules/linux64Gcc/{c,c++}OptKNL). The Opt platform
# the cards use (linux64GccDPInt32Opt) is not touched: new rule files only, and a new platforms/ directory. Untimed; lab-2 is idle while
# d1 and lab-4 run the tuned series. No evaluation here (that is A-058's pre-registered accuracy + paired timing).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env.sh
export CPATH=$HOME/bespoke-solvers/results/deps/prefix/include${CPATH:+:$CPATH}   # as env-of.sh
set -u
O=$R/results/of-native-build-m2; mkdir -p $O
F=$R/results/OpenFOAM/OpenFOAM-v2606; RU=$F/wmake/rules/linux64Gcc
[ -f $RU/c++OptNative ] || printf 'c++DBUG     =\nc++OPT      = -march=native -O3\n\nROUNDING_MATH = -frounding-math\n' > $RU/c++OptNative
[ -f $RU/cOptNative ] || printf 'cDBUG       =\ncOPT        = -march=native -O3\n' > $RU/cOptNative
cat $RU/c++OptNative $RU/cOptNative > $O/rules.txt
gcc -march=native -Q --help=target 2>/dev/null | grep -E "^\s+-march=|^\s+-mtune=" > $O/native-arch.txt
md5sum $F/platforms/linux64GccDPInt32Opt/bin/pimpleFoam $F/platforms/linux64GccDPInt32Opt/lib/libfiniteVolume.so > $O/opt-before.md5
set +eu
. $F/etc/bashrc WM_COMPILE_OPTION=OptNative WM_PROJECT_USER_DIR=$R/results/OpenFOAM/user
set -u
echo "WM_OPTIONS=$WM_OPTIONS" | tee $O/wm.txt
[ "$WM_OPTIONS" = linux64GccDPInt32OptNative ] || { echo "WM_OPTIONS is not linux64GccDPInt32OptNative: stop"; exit 1; }
echo "== build start $(date -u +%FT%TZ)"
(cd $F && ./Allwmake -j 22 -s > $O/log.Allwmake 2>&1); echo "Allwmake rc=$?"
echo "== build end $(date -u +%FT%TZ)"
ls -la $F/platforms/linux64GccDPInt32OptNative/bin/pimpleFoam 2>&1 | cut -c1-160
for t in pimpleFoam blockMesh decomposePar renumberMesh foamDictionary reconstructPar mapFields postProcess; do [ -x $F/platforms/linux64GccDPInt32OptNative/bin/$t ] || echo "MISSING $t"; done
md5sum -c $O/opt-before.md5 && echo "Opt platform unchanged"
grep -c "march=native" $O/log.Allwmake || true
tail -n 5 $O/log.Allwmake
echo "end $(date -u +%FT%TZ)"

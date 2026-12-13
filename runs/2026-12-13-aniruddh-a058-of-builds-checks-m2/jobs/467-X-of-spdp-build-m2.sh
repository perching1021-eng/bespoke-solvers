#!/usr/bin/env bash
# Task A-058 part 2 (pre-registration results/of-native/prereg-a058-spdp.md, sent to orch before this job): build openfoam.com v2606 with
# WM_PRECISION_OPTION=SPDP (scalar = float, solveScalar = double) as a SEPARATE platform linux64GccSPDPInt32Opt, stock Opt flags, in
# lab-2's existing source tree. The DP Opt platform the cards use (linux64GccDPInt32Opt) is not touched (md5-checked). Untimed.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env.sh
export CPATH=$HOME/bespoke-solvers/results/deps/prefix/include${CPATH:+:$CPATH}   # as env-of.sh
set -u
O=$R/results/of-spdp-build-m2; mkdir -p $O
F=$R/results/OpenFOAM/OpenFOAM-v2606
md5sum $F/platforms/linux64GccDPInt32Opt/bin/pimpleFoam $F/platforms/linux64GccDPInt32Opt/lib/libfiniteVolume.so > $O/opt-before.md5
set +eu
. $F/etc/bashrc WM_PRECISION_OPTION=SPDP WM_PROJECT_USER_DIR=$R/results/OpenFOAM/user
set -u
echo "WM_OPTIONS=$WM_OPTIONS" | tee $O/wm.txt
[ "$WM_OPTIONS" = linux64GccSPDPInt32Opt ] || { echo "WM_OPTIONS is not linux64GccSPDPInt32Opt: stop"; exit 1; }
echo "== build start $(date -u +%FT%TZ)"
(cd $F && ./Allwmake -j 22 -s > $O/log.Allwmake 2>&1); echo "Allwmake rc=$?"
echo "== build end $(date -u +%FT%TZ)"
ls -la $F/platforms/linux64GccSPDPInt32Opt/bin/pimpleFoam 2>&1 | cut -c1-160
for t in pimpleFoam blockMesh decomposePar renumberMesh foamDictionary reconstructPar mapFields postProcess; do [ -x $F/platforms/linux64GccSPDPInt32Opt/bin/$t ] || echo "MISSING $t"; done
md5sum -c $O/opt-before.md5 && echo "DP Opt platform unchanged"
grep -c "DWM_SPDP" $O/log.Allwmake || true
tail -n 5 $O/log.Allwmake
echo "end $(date -u +%FT%TZ)"

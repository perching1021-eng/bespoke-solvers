#!/usr/bin/env bash
# A-058: finish the two extra OpenFOAM builds on lab-2 (untimed). Jobs 465 (OptNative) and 467 (SPDP) built src/ only: lab-2's tree
# had no applications/ directory (copied from d1 without it), so `applications/Allwmake: not found` stopped Allwmake before the
# applications and modules, with no pimpleFoam. applications/ was copied from d1's tree (same v2606 source: api-info, src Make/files,
# Allwmake and etc/bashrc md5 identical; manifest md5 checked on both sides at the copy). This job re-runs the top-level Allwmake for each
# platform (src is up to date, so it builds the applications and modules) and checks the binaries. The DP Opt platform the cards use is
# md5-checked unchanged. Then the evaluations run: 471 (native, = job 466 re-queued unchanged) and 472 (SPDP, = job 469 unchanged).
R=$HOME/bespoke-solvers; cd $R || exit 1
set -u
O=$R/results/of-apps-build-m2; mkdir -p $O
F=$R/results/OpenFOAM/OpenFOAM-v2606
[ -x $F/applications/Allwmake ] || { echo "applications/Allwmake missing: STOP"; exit 1; }
md5sum $F/platforms/linux64GccDPInt32Opt/bin/pimpleFoam $F/platforms/linux64GccDPInt32Opt/lib/libfiniteVolume.so > $O/opt-before.md5
for v in "WM_COMPILE_OPTION=OptNative linux64GccDPInt32OptNative" "WM_PRECISION_OPTION=SPDP linux64GccSPDPInt32Opt"; do
  set -- $v
  ( set +eu; . $R/results/deps/env.sh; export CPATH=$R/results/deps/prefix/include${CPATH:+:$CPATH}
    . $F/etc/bashrc $1 WM_PROJECT_USER_DIR=$R/results/OpenFOAM/user; set -u
    [ "$WM_OPTIONS" = $2 ] || { echo "WM_OPTIONS $WM_OPTIONS != $2: stop"; exit 1; }
    echo "== $2 build start $(date -u +%FT%TZ)"
    (cd $F && ./Allwmake -j 22 -s > $O/log.Allwmake-$2 2>&1); echo "$2 Allwmake rc=$?"
    echo "== $2 build end $(date -u +%FT%TZ)"
    for t in pimpleFoam blockMesh decomposePar renumberMesh foamDictionary reconstructPar mapFields postProcess; do
      [ -x $F/platforms/$2/bin/$t ] || echo "$2 MISSING $t"; done
    echo "$2: $(ls $F/platforms/$2/bin | wc -l) binaries, $(find $F/platforms/$2/lib -name '*.so' | wc -l) libraries (DP Opt: $(ls $F/platforms/linux64GccDPInt32Opt/bin | wc -l), $(find $F/platforms/linux64GccDPInt32Opt/lib -name '*.so' | wc -l))"
    grep -c -E "Error [0-9]|error:" $O/log.Allwmake-$2 || true
    tail -n 3 $O/log.Allwmake-$2 )
done
md5sum -c $O/opt-before.md5 && echo "DP Opt platform unchanged"
echo "end $(date -u +%FT%TZ)"

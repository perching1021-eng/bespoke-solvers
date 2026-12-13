#!/usr/bin/env bash
# A-042 at 6a9a057: the restart test verbose (382c passed it; this prints the PASS lines as evidence). lab-2.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
case "$(git -C results/wt-a042m rev-parse HEAD)" in 6a9a057*) ;; *) echo "wt-a042m is not at 6a9a057"; exit 1 ;; esac
git -C results/wt-a042m log --oneline -1 | cut -c1-100
ctest --test-dir results/build-a042m-vm -R solver_restart -V > results/a042-ctest2-m2/restart-v.log 2>&1; echo "ctest rc=$?"
grep -hoE "(PASS|FAIL) +(restart-|reductions-fused|node-blocks).*" results/a042-ctest2-m2/restart-v.log | cut -c1-200
echo "end $(date -u +%FT%TZ)"

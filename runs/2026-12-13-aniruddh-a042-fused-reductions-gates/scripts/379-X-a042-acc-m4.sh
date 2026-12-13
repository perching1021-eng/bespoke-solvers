#!/usr/bin/env bash
# A-042 accuracy check: C1-590 (see a042-acc.inc)
. $HOME/bespoke-solvers/results/a025/jobs/a042-acc.inc
conf_run C1-590
grep -c "Reductions: the flow-rate bulk rides" $O/C1-590.stdout | sed "s/^/key active in the window run (lines): /"

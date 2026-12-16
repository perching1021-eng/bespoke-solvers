#!/bin/bash
# v11b (A-072) after lab-4 job 543: fetch the calibration, show spreads, run the projection, compare with the pre-registration.
# Run from the repo root on the laptop (desk Python only). Real hosts come from results/remote.txt.
set -euo pipefail
H4=$(awk '/^host4:/{print $2}' results/remote.txt); C=results/v11bcal-m4
mkdir -p $C
ssh -o BatchMode=yes "$H4" 'cd bespoke-solvers/results/v11bcal-m4 && tar cf - main/*/record spread-*.txt commit.txt grids.md5 543-X-v11bcal-m4.sh 2>/dev/null' | tar xf - -C $C
ssh -o BatchMode=yes "$H4" 'cat bespoke-solvers/results/queue/logs/543-X-v11bcal-m4.log; echo "rc=$(cat bespoke-solvers/results/queue/logs/543-X-v11bcal-m4.rc 2>/dev/null)"' > $C/job543.log
tail -n 3 $C/job543.log; echo "records: $(ls -d $C/main/*/record | wc -l)"
echo "== spread-main"; cat $C/spread-main.txt; [ -f $C/spread-retime.txt ] && { echo "== spread-retime"; cat $C/spread-retime.txt; }
python3 results/v11b/v11bproj.py > results/v11b/out/run.log 2>&1; echo "proj rc=$?"
python3 results/v11b/prereg_check.py | tee results/v11b/out/prereg_check.md

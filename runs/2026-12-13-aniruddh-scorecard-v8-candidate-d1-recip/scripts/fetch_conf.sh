#!/usr/bin/env bash
# fetch v8 D1+recip gate outputs (lab-2, results/v8d1conf/<tag>) into results/v8d1/conf/<tag>; usage: fetch_conf.sh D1-395b [D1-395r D1-590]
cd /home/bespoke/bespoke-solvers || exit 1
H=$(awk -v k="host2:" '$1==k{print $2}' results/remote.txt)
for t in "$@"; do
  L=results/v8d1/conf/$t; mkdir -p "$L"
  timeout 180 ssh -o BatchMode=yes "$H" "cd ~/bespoke-solvers/results/v8d1conf/$t && tar cf - profile*.csv run.json restart.txt log.txt 2>/dev/null" 2>/dev/null | tar xf - -C "$L"
  echo "$t: $(ls "$L" | wc -l) files"
done
timeout 30 ssh -o BatchMode=yes "$H" "cat ~/bespoke-solvers/results/queue/logs/42[678]-X-v8d1conf-*.log 2>/dev/null" 2>/dev/null | sed -E 's/[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+/<ip>/g; s/<host-pattern, see results/remote.txt>/<host>/g' > results/v8d1/conf/joblogs.txt

#!/usr/bin/env bash
# fetch O-020 outputs (profiles, run.json, restart.txt, stdout tails) for TAG (D1 or D0) from the three hosts into results/o020/fetch/
TAG=$1; PFX=${2:-o020}
cd /home/bespoke/bespoke-solvers || exit 1
for spec in host:n030 host2:n029 host4:n031; do
  hk=${spec%%:*}; n=${spec##*:}
  [ "$TAG" = D0 ] && case $n in n030) n=n032;; n029) n=n027;; n031) n=n033;; esac
  H=$(awk -v k="$hk:" '$1==k{print $2}' results/remote.txt)
  for c in ${TAG}-395b ${TAG}-395r; do
    L=results/o020/fetch/$PFX-$n/$c; mkdir -p $L
    timeout 120 ssh -o BatchMode=yes "$H" "cd ~/bespoke-solvers/results/$PFX-$n/$c && tar cf - profile*.csv run.json restart.txt" 2>/dev/null | tar xf - -C $L
    echo "$PFX-$n/$c: $(ls $L | wc -l) files"
  done
  timeout 30 ssh -o BatchMode=yes "$H" "cat ~/bespoke-solvers/results/$PFX-$n/commit.txt; cat ~/bespoke-solvers/results/queue/logs/*-X-${PFX}*.log 2>/dev/null | grep -E '^--|^==|run.noise|end'" 2>/dev/null | sed -E 's/[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+/<ip>/g; s/<host-pattern, see results/remote.txt>/<host>/g' > results/o020/fetch/$PFX-$n/joblog.txt
done

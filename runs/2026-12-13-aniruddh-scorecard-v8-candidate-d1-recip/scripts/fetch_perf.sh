#!/usr/bin/env bash
# fetch v8 D1+recip timing (ours perf dir + step 0 / pimpleFoam controls) from d1 (perf-d1) and lab-4 (perf-m4); usage: fetch_perf.sh [d1|m4 ...]
cd /home/bespoke/bespoke-solvers || exit 1
for which in ${@:-d1 m4}; do
  case $which in d1) hk=host; M=aniruddh-lab-12900k;; m4) hk=host4; M=aniruddh-lab-12900k-4;; *) continue;; esac
  H=$(awk -v k="$hk:" '$1==k{print $2}' results/remote.txt); L=results/v8d1/perf-$which; mkdir -p "$L/job"
  timeout 300 ssh -o BatchMode=yes "$H" "cd ~/bespoke-solvers/results/wt-v8d1/results/bench && find perf-$M-m60x50x48-mgf2m7rcp -type f -size -2M \( -name '*.json' -o -name '*.txt' -o -name '*.stdout' -o -name '*.md5' -o -name '*.csv' -o -name 'ctest.log' \) -not -path '*processor*' -not -path '*/constant/*' -not -path '*/system/*' | tar cf - -T -" 2>/dev/null | tar xf - -C "$L"
  timeout 300 ssh -o BatchMode=yes "$H" "cd ~/bespoke-solvers/results/v8d1perf-$which && find . -type f -size -2M \( -name '*.json' -o -name '*.txt' -o -name '*.stdout' -o -name '*.md5' -o -name '*.csv' -o -name 'ctest.log' \) -not -path '*processor*' -not -path '*/constant/*' -not -path '*/system/*' | tar cf - -T -" 2>/dev/null | tar xf - -C "$L/job"
  timeout 30 ssh -o BatchMode=yes "$H" "cat ~/bespoke-solvers/results/queue/logs/42[45]-X-v8d1perf-*.log" 2>/dev/null > "$L/job/joblog.txt"
  sed -i -E 's/[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+/<ip>/g; s/<host-pattern, see results/remote.txt>/<host>/g' "$L/job/joblog.txt"
  echo "$which: $(du -sh "$L" | cut -f1); $(cat "$L/job/ofctl-verdict.txt" 2>/dev/null)"
done

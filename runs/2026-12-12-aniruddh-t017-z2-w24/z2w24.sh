#!/usr/bin/env bash
# Scorecard accuracy run with a ~24-turnover window (orch's condition on min_avg_window 15). Same as run.sh z2 stage 2, window 3000.
export OMP_NUM_THREADS=6
echo "start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
nice -n 5 mpirun --bind-to none -n 2 /home/bespoke/bespoke-solvers/results/build-acc20/channel395 -grid /home/bespoke/bespoke-solvers/results/a008/grid-z2.dat --set time.cfl=1.0 \
  -init restart:/home/bespoke/bespoke-solvers/results/t017/z2-s1/restart.bin -steps 11030 -stats 0 -every 7 -log 250 -save 11030 -out /home/bespoke/bespoke-solvers/results/t017/z2-w24 > /home/bespoke/bespoke-solvers/results/t017/z2-w24.stdout 2>&1
echo "rc=$? $(cat /home/bespoke/bespoke-solvers/results/t017/z2-w24/restart.txt 2>/dev/null) end $(date -u +%FT%TZ)"

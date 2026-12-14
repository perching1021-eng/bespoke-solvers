#!/usr/bin/env bash
# A-063: fields across the D1-395b window for the old/new peak Courant-number ratio (orch 13:59 UTC: >= 5 fields, the distribution).
# Replays job 534's window from its own spin-up restart (a063conf2/D1-395b-spin1) with the same build (4bdffc2a), keys and np 4, as 8
# chained segments (7 x 1874 + 1875 = 14993 steps, job 534's window), saving each segment's end field. Statistics off (they do not feed
# back). The last field should equal job 534's final restart.bin (checked below: a determinism check). Untimed.
C=4bdffc2a
. $HOME/bespoke-solvers/results/a063/a063conf2.inc
S=$O/D1-395b-sample; rm -rf $S; mkdir -p $S
prev=restart:$O/D1-395b-spin1/restart.bin
for s in 1 2 3 4 5 6 7 8; do
  n=1874; [ $s = 8 ] && n=1875
  d=$S/seg$s
  mpi 0,1,2,3 -grid $O/grid-d1b.dat $KEYS $NOISE -init $prev -steps $n -stats 1000000000 -log 1000 -save $n -out $d > $d.stdout 2>&1 \
    || { echo "seg $s rc=$?"; break; }
  echo "seg $s: $(head -n 1 $d/restart.txt)"; prev=restart:$d/restart.bin
done
cmp $S/seg8/restart.bin $O/D1-395b/restart.bin && echo "seg8 == job 534's final field (bitwise)" || echo "seg8 differs from job 534's final field"
echo "end $(date -u +%FT%TZ)"

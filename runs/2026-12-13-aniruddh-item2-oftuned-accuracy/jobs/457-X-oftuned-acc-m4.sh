#!/usr/bin/env bash
# External review ITEM 2 (c): accuracy of the fastest 3 numerics configs among C4-C9 by the lab-2 screen (job 454, x16 np 4):
# C4 pFinal relTol 0.05 (0.728 s), C9 = C4 + GAMG smoother DIC (0.735 s), C8 nCorrectors 1 (0.761 s). Untimed (lab-4, idle; the
# machine is immaterial for accuracy), the three runs concurrent, no binding. run_accuracy.sh from main 52785b5 (wt-main53), stock mesh,
# consistent IC, T_HALF 1500, np 4, as the stock baseline o007-of-consistent; FOAM_SET carries the config. Then forcing_retau.py,
# to_profile.py --start 1500 --times 3000 4500 and compare.py --halves (errors.json) per config. The judgement (primary rule and the
# S1/S2 sensitivities, sent to orch 20:57 UTC before any accuracy result) is done on the laptop from the fetched errors.json.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/oftuned-acc-m4; mkdir -p $O; : > $O/commit.txt
W=$R/results/wt-main53
[ -d $W ] || git worktree add -q --detach $W 52785b5
git -C $W checkout -q -f --detach 52785b5 && git -C $W log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
case "$(git -C $W rev-parse HEAD)" in 52785b5*) ;; *) echo "wt-main53 is not at 52785b5"; exit 1 ;; esac
F="system/fvSolution"
declare -A CFG=(
  [c4]="$F:solvers/pFinal/relTol=0.05"
  [c9]="$F:solvers/pFinal/relTol=0.05;$F:solvers/p/smoother=DIC;$F:solvers/pFinal/smoother=DIC"
  [c8]="$F:PIMPLE/nCorrectors=1"
)
echo "== start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
for c in c4 c9 c8; do
  ( FOAM_SET="${CFG[$c]}" T_HALF=1500 MPIRUN_FLAGS="--bind-to none" bash $W/cases/channel395/openfoam/run_accuracy.sh 4 item2-$c > $O/run-$c.log 2>&1
    echo "$c run rc=$? $(date -u +%T)" ) &
  sleep 5
done
wait
echo "== runs done $(date -u +%FT%TZ)"
for c in c4 c9 c8; do
  C=$W/cases/channel395/openfoam/runs/item2-$c; P=$O/$c-prof; X=$O/extra-$c; mkdir -p $X
  [ -f $C/log.pimpleFoam ] || { echo "$c: no log"; continue; }
  cp $C/log.foamSet $X/foamSet.txt 2>/dev/null || : > $X/foamSet.txt
  python3 $W/cases/channel395/openfoam/forcing_retau.py $C/log.pimpleFoam --window 300 --from 0 --to 4500 > $X/forcing_retau.txt
  python3 $W/cases/channel395/openfoam/to_profile.py $C --start 1500 --times 3000 4500 -o $P > $X/to_profile.txt
  python3 $W/cases/channel395/validate/compare.py --sim $P/profile.csv --label $c --halves $c $P/profile_h1.csv $P/profile_h2.csv --out $X/cmp > $X/compare.txt 2>&1
  head -n 40 $C/log.pimpleFoam > $X/log.pimpleFoam.head; tail -n 40 $C/log.pimpleFoam > $X/log.pimpleFoam.tail
  grep -h "Courant Number" $C/log.pimpleFoam | awk '{print $6}' | sort -g | tail -n 1 > $X/max_courant.txt
  echo "== $c: Re_tau $(grep -o 'Re_tau [0-9.]*' $X/to_profile.txt | head -n 3 | awk '{print $2}' | paste -sd' ' -), max Co $(cat $X/max_courant.txt); edits: $(cat $X/foamSet.txt | tr '\n' ' ' | cut -c1-200)"
  tail -n 12 $X/compare.txt
done
echo "end $(date -u +%FT%TZ)"

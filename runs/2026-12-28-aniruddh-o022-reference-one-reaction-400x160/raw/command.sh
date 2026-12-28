cd ~/bespoke-solvers/results/o022/runs; A="python3 ../../oacc/cases/counterflow2d/accuracy.py --variant one-reaction"; grep -o '"[a-z_-]*": *\[ *"T"' ../../oacc/bench/eval/counterflow2d.json
O=../../oelem; M=from-m4; run="--run ours=$O/one100 --run ours200=$O/one200"
R="--ref $M/T3-mp-co00125,$M/T3-cont-co005 --ref-coarser P2-mp-co00125,T2-bal-co005"; S="--ref-step $M/T3-cont-co01:$M/T3-cont-co005"
$A $R --ref-step T3-mp-co0025:$M/T3-mp-co00125 $S $run --out ../../oacc/one-a.json | grep -A4 "t 0.[123] "
echo "== factor 4 in the step"; $A $R --ref-step $M/T3-mp-co005:$M/T3-mp-co00125 $S --out ../../oacc/one-a4.json | grep -A1 "t 0.1 "
echo "== mp-co0025 as reference with its own halving"; $A --ref T3-mp-co0025 --ref-coarser P2-mp-co0025 --ref-step $M/T3-mp-co005:T3-mp-co0025 --out ../../oacc/one-a5.json | grep -A1 "t 0.1 "
echo "== 0.5"; $A --ref $M/T3-cont-co01 --ref-coarser T2-bal-co01 --ref-step T2-bal-co01:T2-bal-co005 $run --out ../../oacc/one-b.json | grep -A4 "t 0.5 "
ls -d ../runs/*stock* ../runs/*tut* 2>/dev/null; ls ../../oacc

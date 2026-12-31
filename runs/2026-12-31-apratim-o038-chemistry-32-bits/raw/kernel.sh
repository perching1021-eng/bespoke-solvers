#!/bin/zsh
# indication only: kernel time on stored states of the 200x80 GRI run, final code (806b259a), GCC 16, laptop with 2 doubles per vector; versions in turn
cd $REPO/results/o038; G=../o033/gri
for r in 1 2; do for t in 0.05 0.2; do s=8; [ $t = 0.2 ] && s=1; for b in f64-2 f64-4 f64-8 f32-2 f32-4; do echo "round $r, $t s, $b: $(./gcc-$b/chem_check $G/reactionsGRI $G/thermo.compressibleGasGRI balanced in/200/$t/chemistry.txt $s 1e-2,1e-8,2 | grep -E '^. 1e|parts' | tr '\n' ' ')"; done; done; done; echo KERNEL DONE

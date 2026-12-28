#!/usr/bin/env bash
cd ~/bespoke-solvers/results/o024; rm -rf prof; cp -r counterflow2d prof
python3 - <<'P'
p='prof/src/chemistry/integrator.cpp'; s=open(p).read()
s=s.replace('namespace cf2d::chemistry {\n','#include <x86intrin.h>\nstatic unsigned long long tk[4];\nstruct Tk{int i;unsigned long long t=__rdtsc();~Tk(){tk[i]+=__rdtsc()-t;}};\nstruct Pr{~Pr(){fprintf(stderr,"cycles rates+jac %.3g rates %.3g factor %.3g solve %.3g\\n",(double)tk[0],(double)tk[1],(double)tk[2],(double)tk[3]);}} pr_;\nnamespace cf2d::chemistry {\n',1)
s=s.replace('Work& w, bool jac) const {','Work& w, bool jac) const {\n  Tk tk_{jac?0:1};',1) if 'Work& w, bool jac) const {' in s else s
s=s.replace('factor(Vec* a) const {','factor(Vec* a) const { Tk tk_{2};',1); s=s.replace('solve(const Vec* a, Vec* b) const {','solve(const Vec* a, Vec* b) const { Tk tk_{3};',1)
open(p,'w').write(s)
P
(set +u; . ../deps/env-of.sh; export FOAM_USER_APPBIN=$PWD/bin; mkdir -p bin; wmake chemStates > wmake.log 2>&1 || tail -5 wmake.log; taskset -c 14 bin/chemStates -case snap -time 0.05 -dt 3.7e-4 -out $PWD/states-0.05.txt | grep us/cell; touch states.ok) &
for w in 4 1; do (cmake -S counterflow2d -B build-w$w -DCF2D_LANES=$w; make -C build-w$w) > make-$w.log 2>&1 & done
(cmake -S prof -B build-prof -DCF2D_LANES=4; make -C build-prof chem_check) > make-prof.log 2>&1 & 
(cmake -S prof -B build-prof1 -DCF2D_LANES=1; make -C build-prof1 chem_check) > make-prof1.log 2>&1 & 
while [ ! -e states.ok ]; do sleep 1; done; rm states.ok; sleep 1; grep -h error make-*.log
R="data/reactionsGRI data/thermo.compressibleGasGRI states states-0.05.txt 3.7e-4 8"
taskset -c 0 build-w4/chem_check $R 1e-1 1e-2 1e-3 1e-4 > wp-w4.txt & taskset -c 4 build-w1/chem_check $R 1e-2 1e-3 > wp-w1.txt &
taskset -c 8 build-prof/chem_check $R 1e-3 > wp-prof.txt 2>&1 & taskset -c 10 build-prof1/chem_check $R 1e-3 > wp-prof1.txt 2>&1 &
for j in $(jobs -p | tail -4); do wait $j; done
cat wp-w4.txt; tail -n +4 wp-w1.txt; tail -n 2 wp-prof.txt wp-prof1.txt

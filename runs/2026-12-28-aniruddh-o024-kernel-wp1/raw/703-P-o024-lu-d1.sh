#!/usr/bin/env bash
cd ~/bespoke-solvers/results/o024; rm -rf prof; cp -r counterflow2d prof
python3 - <<'P'
p='prof/src/chemistry/integrator.cpp'; s=open(p).read()
s=s.replace('namespace cf2d::chemistry {\n','#include <x86intrin.h>\nstatic unsigned long long tk[12],nk[12],t0_=__rdtsc();\nstatic inline void sec(int i){unsigned long long t=__rdtsc();tk[i]+=t-t0_;nk[i]++;t0_=t;}\nstruct Pr{~Pr(){const char*n[12]={"T,logs","janaf","M sums","args","exp","reactions(rhs)","energy(rhs)","reactions(jac)","energy(jac)","factor","solve","other"};for(int i=0;i<12;++i)if(nk[i])fprintf(stderr,"%-15s %6.1f %% %8.0f ref-cycles/call\\n",n[i],100.0*tk[i]/(tk[0]+tk[1]+tk[2]+tk[3]+tk[4]+tk[5]+tk[6]+tk[7]+tk[8]+tk[9]+tk[10]+tk[11]),(double)tk[i]/nk[i]);}} pr_;\nnamespace cf2d::chemistry {\n',1)
def after(m,t,c=1):
    global s; assert m in s,m; s=s.replace(m,t+m,c)
after("  const double lpr = std::log(kPstd / kR);","  sec(11);\n"); after("  for (int i = 0; i < n; ++i) {\n    const Janaf& a = th[i];","  sec(0);\n")
after("  Vec total;","  sec(1);\n"); after("  const int na = static_cast<int>(arr.size())","  sec(2);\n"); after("  double* k = w.k[0].v;","  sec(3);\n")
after("  for (int i = 0; i < neq; ++i) LANES f[i][l] = 0.0;\n  if (jac)","  sec(4);\n"); after("  // Energy: dT/dt","  sec(jac?7:5);\n")
s=s.replace("  if (!jac) return;\n  for (int k = 0; k < nnz","  if (!jac) { sec(6); return; }\n  for (int k = 0; k < nnz",1)
s=s.replace("  LANES w.j[diag[n]][l] -= ic[l] * (cpw[l] + f[n][l] * cdc[l]);\n","  LANES w.j[diag[n]][l] -= ic[l] * (cpw[l] + f[n][l] * cdc[l]);\n  sec(8);\n",1)
s=s.replace("factor(Vec* a) const {\n","factor(Vec* a) const {\n  sec(11); struct E{~E(){sec(9);}} e_;\n",1); s=s.replace("solve(const Vec* a, Vec* b) const {\n","solve(const Vec* a, Vec* b) const {\n  sec(11); struct E{~E(){sec(10);}} e_;\n",1)
open(p,'w').write(s)
P
for w in 4 1; do (cmake -S counterflow2d -B build-w$w -DCF2D_LANES=$w; make -C build-w$w) > make-$w.log 2>&1 & (cmake -S prof -B build-prof$w -DCF2D_LANES=$w; make -C build-prof$w chem_check) > make-prof$w.log 2>&1 & done; wait; grep -h error make-*.log
R="data/reactionsGRI data/thermo.compressibleGasGRI states states-0.05.txt 3.7e-4 8"
(cd build-w4 && taskset -c 12 ctest | tail -3 > ../ct.txt) &
taskset -c 0 build-w4/chem_check $R 1e-1 1e-2 1e-3 > wp-w4.txt & taskset -c 4 build-w1/chem_check $R 1e-1 1e-3 > wp-w1.txt &
taskset -c 8 build-prof4/chem_check $R 1e-3 > wp-prof4.txt 2>&1 & taskset -c 10 build-prof1/chem_check $R 1e-3 > wp-prof1.txt 2>&1 & wait
head -1 ct.txt; cat wp-w4.txt; tail -n +4 wp-w1.txt; tail -n +5 wp-prof4.txt; echo "-- W=1"; tail -n +5 wp-prof1.txt

#!/usr/bin/env python3
"""Adds counters to a copy of the kernel: underflow flags, subnormal entries, smallest pivot, growth, largest rate constant. python3 make_watch.py COPY"""
import sys
p = sys.argv[1] + "/src/chemistry/integrator.cpp"
s = open(p).read()


def add(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old)
    s = s.replace(old, new)


add('#include <cmath>\n', '#include <cmath>\n#include <cfenv>\n')
add('''namespace cf2d::chemistry {
namespace {
''', '''namespace cf2d::chemistry {
namespace {
struct Watch {
  long steps = 0, under_j = 0, under_lu = 0, under_solve = 0, sub = 0;
  double piv = 1e300, growth = 0, big = 0, kmax = 0;
  ~Watch() {
    std::printf("WATCH batches %ld; with an underflow in rates and Jacobian %ld, LU %ld; solves with one %ld; subnormal entries after LU %ld; "
                "smallest pivot * h gamma %.2e; largest growth %.2e; largest entry %.2e; largest rate constant %.2e\\n",
                steps, under_j, under_lu, under_solve, sub, piv, growth, big, kmax);
  }
} watch;
''')
add('''    t.rates(x.data(), f.data(), w, true, p, src);
''', '''    std::feclearexcept(FE_ALL_EXCEPT);
    t.rates(x.data(), f.data(), w, true, p, src);
    ++watch.steps;
    watch.under_j += std::fetestexcept(FE_UNDERFLOW) != 0;
''')
add('''    t.factor(a.data());
''', '''    double before[W] = {}, after[W] = {};
    for (const Mat& m : a) for (int l = 0; l < W; ++l) before[l] = std::max(before[l], std::fabs(double(m[l])));
    std::feclearexcept(FE_ALL_EXCEPT);
    t.factor(a.data());
    watch.under_lu += std::fetestexcept(FE_UNDERFLOW) != 0;
    static const std::set<int> pivots(t.piv.begin(), t.piv.end());
    for (int k = 0; k < t.nnz; ++k) {
      const bool pivot = pivots.count(k);
      for (int l = 0; l < W; ++l) {
        if (cell[l] < 0) continue;
        const Real z = a[k][l];
        watch.sub += std::fpclassify(z) == FP_SUBNORMAL;
        const double e = pivot ? 1 / double(z) : double(z);
        after[l] = std::max(after[l], std::fabs(e));
        if (pivot) watch.piv = std::min(watch.piv, e / ihg[l]);
      }
    }
    for (int l = 0; l < W; ++l)
      if (cell[l] >= 0) { watch.growth = std::max(watch.growth, after[l] / before[l]); watch.big = std::max(watch.big, after[l]); }
''')
add('''      t.solve(a.data(), us);
''', '''      std::feclearexcept(FE_ALL_EXCEPT);
      t.solve(a.data(), us);
      watch.under_solve += std::fetestexcept(FE_UNDERFLOW) != 0;
''')
add('''    LANES { k1[l] = real(kf[l], kLeastK);''', '''    LANES watch.kmax = std::max(watch.kmax, std::max(kf[l], kr[l]));
    LANES { k1[l] = real(kf[l], kLeastK);''')
open(p, "w").write(s)

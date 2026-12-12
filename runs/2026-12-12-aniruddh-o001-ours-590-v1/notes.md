# Run: o001-ours-590-v1 (O-001 hold-out, scorecard v1)

**Question:** with the merged main build (397a509), the build of the v1 scorecard evidence, does the 590 hold-out reproduce
`o001-ours-590`?

**Setup:**
- The same plan as `o001-ours-590`, stage 2 only: from `results/o001/s1/restart.bin`, 22346 steps, statistics from step 2032 every
  20. `case.Ubulk` 0.21907, `case.re_tau_target` 590, `time.cfl` 1.0, 2 ranks × 6 threads.
- Built from main 397a509 (`results/build-acc20`); the original used build-a006.

**Result:**
- **Bitwise identical** to `o001-ours-590`: the data rows of profile.csv and of both halves, and restart.bin. Only the provenance
  header line differs.
- $\mathrm{Re}_\tau$ 631.07 against DNS 587.19.

**Conclusion:**
- The merged A-002 build changes nothing in this run.
- The config keys `poisson.fftw_plan` and `poisson.fftw_wisdom` that it writes are at their defaults (`estimate`, none) and have no
  effect.
- This run replaces `o001-ours-590` in scorecard v1, so the main and hold-out configs come from the same build.

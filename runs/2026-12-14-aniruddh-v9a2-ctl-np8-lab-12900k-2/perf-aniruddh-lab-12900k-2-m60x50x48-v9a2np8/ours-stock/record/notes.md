# Run: perf-ours-stock-m60x50x48-v9a2np8

**Question:** T-018: our solver's time per step at stock (60x50x48 per box, run.dims auto, time.cfl 1.0, FFTW measure+wisdom, --set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set momentum.reciprocal=true --set projection.reciprocal=true --set momentum.tendency_fp32=true --set momentum.fused_stage=true --set run.grid_alpha_s=5e-7 --set run.grid_beta_s_per_byte=4.7e-10; pre-run burn 60 s (triad on the run's cores) before every repeat (PRE_BURN); run prefix 'setarch x86_64 -R'), aniruddh-lab-12900k-2
**Setup diff vs previous comparable run:** (code commit, config, machine, pinning)
**Result:** the key numbers (median, spread).
**Conclusion:** what we now believe, and how confident we are.
**Next:**

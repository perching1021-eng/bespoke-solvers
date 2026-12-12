# Run: t008-noise-ours-x4-lab-12900k (T-008)

**Question:** how much does our solver's time per step vary from run to run on the lab desktop, on the T-018 x4 np 1 command? This
is the same test as `t008-noise-ours-x4` on `aniruddh-laptop`.

**Setup:**
- 10 repeats of the T-018 ours x4 np 1 command: 80×50×120, the T-017 40×50×60 recipe at x4, FFTW measure with wisdom, 125 steps,
  5 warm-up steps excluded. Pinned to P-core 0.
- Build: main 434e608, Release, `-march=native`.
- Governor `powersave`, whole machine idle (queue slot X), thermald-managed power limit (cooling-limited; corrected 08:50 UTC). The clocks are in `clocks.txt`. The hostname is replaced by
  the machine id.
- **Disclosure:** the 1-minute load was 6.97 at the start. It came from this job's own 16-rank triad, which had just finished; no other
  process ran (exclusive slot). As on the laptop, the start condition was not met as written.

**Result:** time per step in ms, repeats 0–9 in order:
109.5, 109.3, 109.8, 109.8, 109.6, 109.6, 109.7, 109.6, 109.6, 109.3.

| median | spread (max − min)/median | stdev / mean | laptop median |
|---|---|---|---|
| 109.6 ms | 0.5 % | 0.16 % | 131.2 ms |

**Conclusion:** on this machine our time per step is stable to well under the 5 % gate, about 4× quieter than on the laptop. One rank
is 1.20× faster here than on the laptop. Confidence: high.

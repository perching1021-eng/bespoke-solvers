# Run: o017-mg-exposure-lab-12900k (latency exposure of the multigrid, and the cause of the FFT exposure gap; d1 job 330)

**Question** (orch, 2026-12-13 01:26 UTC):
1. How much of an injected per-message delay does the **multigrid** layout expose? v8 applied the FFT solver's 1.596 (v2) to it.
2. Why is the FFT exposure 1.596 in v2 (d1, job 140) but 0.843 in v8 (lab-4, job 168)?
   - Both used the same mesh, the same `run.dims`, the same message counts and the same injected time.
   - Their repeat spreads are 10× below the gap.

**Setup:** d1 (`aniruddh-lab-12900k`), queue job 330 (`job-330.sh`, `job-330.log`, `expo-body.inc`). It resubmits 329, which failed
because `libmpicount.so` was not built in d1's `wt-a025`.
- **Run shape:** np 4 pinned to P-cores, 1 thread, `bench/run_scaling.py --mpicount`. Long runs only: 205 steps at stock (60x76x90 per
  box), 60 at x16, 5 warm-up steps.
- **Exposure:** (median $t_\text{inj}$ − median $t_\text{base}$) / injected time per step, with an injection of 20 µs per message
  (`bench/model/project.latency_exposure`'s definition, `expo_analyse.py`).
- **Interleaving:** 5 rounds. In each round every config runs base, then inj, back to back. The order flips every round, so drift
  between the runs cancels.
- **Configs:**
  - `fft`: the A-005 perf build a43b709 (solvers tree = main 665ced3), FFT, `run.dims mpi` (v2's recipe);
  - `fftv2`: **v2's own binary** (434e608, job 140's), same keys;
  - `mgs` / `mgx`: a43b709, multigrid mixed, 2 fixed V(2,1) cycles, `run.dims auto`, at stock / x16;
  - `fftv2-seq`: **a replay of job 140's order** with v2's binary: base ×3, then inj ×3. It ran first, from an idle machine.

**Result** (`exposure.json`; per-round exposures in brackets):

| config | base ms/step | inj ms/step | injected ms/step | exposure | rounds |
|---|---|---|---|---|---|
| `mgs` multigrid, stock | 36.11 | 42.11 | 5.53 | **1.084** | 1.16, 1.08, 1.08, 1.22, 1.10 |
| `mgx` multigrid, x16 | 587.28 | 600.76 | 13.05 | **1.033** | 1.10, 1.08, 1.14, 0.86, 1.11 |
| `fft` a43b709, interleaved | 25.15 | 26.06 | 1.41 | 0.644 | 0.90, 0.47, 0.81, 0.63, 0.79 |
| `fftv2` v2 binary, interleaved | 31.95 | 33.02 | 1.41 | 0.756 | 0.70, 0.94, 0.64, 0.32, 0.86 |
| `fftv2-seq` v2 binary, job 140's order | 30.39 | 32.26 | 1.41 | **1.328** | base runs 30.39, 30.29, 30.97; inj runs 31.59, 32.26, 32.58 |

- **Messages per step:**
  - multigrid: 244 sends and 25 collectives, no all-to-alls (x16: 620 sends);
  - FFT: 50 sends, 4 collectives and 12 all-to-alls.

**Conclusion:**
1. **The multigrid exposes about 1.1 of the injected delay:** 1.08 at stock and 1.03 at x16 on d1. Lab-4's job 170 gives 1.14 at stock
   (`o017-mg-exposure-lab-12900k-4`). Its many small sequential messages expose a little more than the delay itself, and more than the
   FFT's few large ones.
2. **The FFT gap is an artefact of the order of the runs, not of the build or the machine.**
   - Interleaved, the FFT exposure is 0.64 (current build) and 0.76 (v2's binary) on d1, and 0.87 on lab-4 (job 170). Lab-4's
     sequential 0.843 agrees with these.
   - Replaying job 140's order with v2's binary on d1 gives 1.33, close to the old 1.596.
   - The mechanism shows in the run times. The three inj runs come after the three base runs, and their times rise steadily (31.59 →
     32.58 ms) while the package heats from 37 °C to 90 °C in the job's first minute (`clocks.txt`). The injected delay is only 4.7 % of
     the FFT step, so a 3 % drift moves the exposure by about 0.6.
3. **pimpleFoam's exposure (0.99, v2, also sequential) is not affected in the same way.** Its injected delay is 52 ms on a 29.5 ms step
   (177 %), so a 3 % drift moves it by less than 0.02.
4. **For projection v8b:** ours (multigrid) gets 1.137, the larger of the two machines' stock values, instead of the FFT's 1.596. v8's
   1.596 was conservative for ours.

**Caveats:**
- One desktop. d1 is cooling-limited (90–97 °C under thermald), and its base spreads are 3–4 % at stock. That is why only interleaved
  pairs are used.
- The FFT rounds scatter (0.32–0.94) because the signal is small.
- The exposure is measured at 20 µs per message and applied to the model's 2 µs. The FFT, pimpleFoam and v2 projections make the same
  extrapolation. The 100 µs check is lab-4 job 171.

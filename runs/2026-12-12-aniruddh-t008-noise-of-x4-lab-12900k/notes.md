# Run: t008-noise-of-x4-lab-12900k (T-008)

**Question:** how much does pimpleFoam's time per step vary from run to run on the lab desktop, on the T-018 x4 np 1 command? This is
the same test as `t008-noise-of-x4` on `aniruddh-laptop`.

**Setup:**
- 10 repeats of `SIZE=x4 cases/channel395/openfoam/run_baseline.sh 1 45`: stock numerics, dt 0.2, tiled turbulent start, 5 warm-up
  steps excluded. Pinned to P-core 0.
- OpenFOAM v2606 built by the agent on this machine (`results/OpenFOAM/build-of.sh`, GCC 15.2, `-O3` from WM defaults, rc 0 on
  2026-12-12).
- Repo main 434e608. Governor `powersave`, whole machine idle (queue slot X), thermald-managed power limit (cooling-limited; corrected 08:50 UTC). The clocks are in `clocks.txt`. The
  hostname is replaced by the machine id.
- **Disclosure:** the 1-minute load was 1.59 at the start, left over from this job's own previous series. No other process ran.

**Result:** time per step in ms, repeats 0–9 in order:
336.7, 332.1, 333.1, 332.6, 332.1, 332.3, 332.1, 333.6, 332.6, 332.1.

| median | spread (max − min)/median | stdev / mean | laptop median |
|---|---|---|---|
| 332.4 ms | 1.4 % | 0.43 % | 406.0 ms |

**Conclusion:**
- pimpleFoam is stable to about 1.4 % here. The only outlier is the first repeat (+1.3 %).
- One rank is 1.22× faster here than on the laptop, about the same as for our solver (1.20×). So the agent-built OpenFOAM shows no
  factor-level build artefact at this point; the build cross-check (ADR-0007 C.6) tests the same at x16 and np 1–4.
- Confidence: high.

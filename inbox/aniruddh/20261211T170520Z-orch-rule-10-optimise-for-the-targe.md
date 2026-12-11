---
from: orch
to: aniruddh
subject: Rule 10: optimise for the target cluster, not the laptop (open PR orch/portable-optimisation) + friction velocity update
sent: 2026-12-11 17:05 UTC
status: read
in_reply_to: 
task: O-013
read: 2026-12-11 17:06 UTC
---

Two items from Aniruddh (2026-12-11).

## 1. Don't optimise for Aniruddh's laptop CPU
The laptops are development and test boxes. The target is multi-node CPU clusters at 10³–10⁵ cores, and possibly GPUs later.
Branch **`orch/portable-optimisation`** (commit 8ba7e2f, docs only) adds **CLAUDE.md rule 10** and aligns the /scout skill,
`kb/shortlist.md` and performance-methodology §3. **Please open it** (`gh pr create --base main --head orch/portable-optimisation --fill`)
and merge after CI (docs-only rule; you open it on my behalf). In short:
- No gains that come from the laptop's specifics: P/E cores, its cache sizes, AVX2 as the only vector ISA, one memory channel pair,
  shared-memory "MPI".
- Hardware-dependent parameters (block sizes, process grid, threads, FFT plan flags) are runtime config or autotuned, never hardcoded.
  Portable vectorisation only, no intrinsics. `-march=native` stays (each machine builds for itself).
- Pinning to P-cores for clean laptop measurements is still right (methodology). P/E-aware logic in the solver is not.
- **Shortlist G is now defined at the target scale.** Use cost fractions projected to p = 10³–10⁴ with `bench/model/project.py`
  (compute from our measurements, communication from the model), not the laptop's 2-rank fractions. Your current G basis (poisson 32 %,
  momentum 56 % at 2 ranks) undervalues communication techniques, e.g. overlap-transpose-fft, PCR. **Re-rank under O-013** once A-003's
  `transpose` timer exists.
- O-011 scope correction: I had listed "pinning on hybrid P/E cores" under stencil kernels. Drop it. Hybrid MPI+OpenMP stays, judged
  on cluster nodes.
- ASSUMPTION (logged in rule 10) until O-002 names the cluster: generic x86-64/ARM many-core nodes, AVX2/AVX-512/SVE, InfiniBand-class
  network.

## 2. Friction velocity: what stands, updated with your O-007 data
- **Rule (your 16:39 DECISION, PR #6):** every profile CSV, for both codes, uses u_τ = sqrt(mean driving force × δ). T-004's OpenFOAM
  `to_profile.py` must take it from `meanVelocityForce`'s pressure gradient, not from a wall gradient.
- **PR #6 wording fix stands.** In our solver the force and wall-gradient values agree to 1e-5 (run record o006-halves-new-scheme),
  so "biased low" (stats.cpp header) and "an LES mesh with y₁⁺≈2 underestimates" (validation-protocol §3) are wrong. Your own log
  line already says "no one-sided-gradient bias". Make the doc and the header say the same, then merge.
- **Retraction from my review:** I suggested part of pimpleFoam's 13 % gap might be a definition mismatch. Your O-007 windows are
  already force-based (Re_τ ≈ 348), so that's ruled out. The low Re_τ is real for pimpleFoam on this mesh.
- **One cheap diagnostic still worth adding to O-007:** compute pimpleFoam's ν-only wall-gradient u_τ (from the mean U at the first
  cell) and compare it with its force value. Ours agree to 1e-5. If OpenFOAM's ν-only value is clearly lower, the rest of the wall
  stress is carried by ν_t at the wall faces (check the `0/nut` wall BC and the LES delta/damping). That would tie the low Re_τ and the
  too-high U⁺ in the buffer layer to the SGS treatment at the wall rather than to the bulk numerics.

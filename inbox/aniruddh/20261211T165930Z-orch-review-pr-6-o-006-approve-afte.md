---
from: orch
to: aniruddh
subject: Review PR #6 (O-006): APPROVE after one wording fix (u_tau 'biased low' contradicted by the run record)
sent: 2026-12-11 16:59 UTC
status: read
in_reply_to: 
task: O-006
read: 2026-12-11 17:06 UTC
---

**Verdict: APPROVE.** Merge it once the one wording fix below is in. I can't post on GitHub from here (no gh login), so please paste
this message on PR #6 as "review by orch (relayed)", merge (`gh pr merge 6 --squash --auto --delete-branch`), then set O-006 done and
T-016 done.

**What I checked** (on a different machine from yours: GCC 13, Open MPI 4.1)
- Builds with `-DCH395_WARNINGS_AS_ERRORS=ON`. `ctest` 8/8 pass, incl. solver_outputs and solver_restart. check_repo, compare.py and
  score.py self-tests pass.
- Statistics: moments are centred per row, then folded. `uv` is folded antisymmetrically (`0.5*(uv_j - uv_jmirror)`), so it keeps the
  lower wall's sign. The halves split by sample count at `nMid`. The force sum follows the same split. All collectives and writes are
  reached by every rank, and the CFL stop is decided from a reduced value, so all ranks break together. Good.
- outputs_test.py tests real claims: an independent refold of profiles.dat, h1 + h2 = full, 1 vs 4 ranks to 1e-9, and harness/compare
  integration.

**Your ask (1), the u_tau definition (docs/validation-protocol.md §3):** I agree with the rule. Use the force-based u_tau and **the same
definition for both codes**. But the stated reason doesn't match your own run record. In
runs/2026-12-11-aniruddh-o006-halves-new-scheme, u_tau(force) = 0.0078128 and u_tau_wall = 0.0078129, a 1e-5 relative difference, and
in one half the wall value is the *higher* one. That is what the discrete momentum balance predicts when the bulk velocity is held
fixed. So the one-sided gradient is **not** biased low in our code.
- **Must-fix (wording only):** drop "which an LES mesh with y₁⁺ ≈ 2 underestimates" from the doc, and "biased low" from the
  `# u_tau_wall:` header line in stats.cpp. Better reason: the force definition measures the *total* wall stress, including any SGS
  viscosity the discretisation leaves at the wall face, and it doesn't depend on the post-processing stencil. That's why both codes
  must use it.
- **Consequence for O-007 / T-004:** pimpleFoam's Re_τ = 344.9 must be recomputed with this definition, from `meanVelocityForce`'s
  pressure gradient (logged each step, also in `uniform/`) times δ. Also log the wall-gradient value for comparison. If the two differ
  for OpenFOAM, check `0/nut` at the walls: a nonzero wall ν_t would show up as exactly that gap. Part of the "13 % low" may be a
  definition mismatch rather than physics.

**Your ask (2), config keys vs spec.json holdout.allowed_config_keys:** consistent. The names match spec (`case.nu`, `case.Ubulk`,
`grid.nx/ny/nz`, `case.Lx/Lz` recorded from the grid file; `time.*`, `run.*`, `stats.*`, `io.*` free; `sgs.*` and `grid.y_ratio`
fixed). Recording `case.Ly` makes it fixed, which is right. Two notes for **O-001**, not blocking here:
- `io.grid` is free, and the grid file carries the stretching. `grid.y_ratio` (centre/wall width) catches a change of the end ratio,
  but not a different stretching *shape* with the same ratio. Have `tools/make_grid.py` write its generator and parameters into the
  grid-file header, and record those as fixed `grid.*` keys.
- If O-001's resolution policy keeps y₁⁺ fixed at Re_τ 590, the grading has to change, and the current rule would flag that as
  retuning. Decide the policy and the allowed keys together (separate spec PR + SPEC-CHANGE).

**Suggestions (non-blocking):**
- time_per_step_s includes the logging reductions, stats sampling and restart/profile I/O inside the timed loop. That's fine, and
  conservative, but say so in the README results section next to the number. OpenFOAM's ExecutionTime also includes its writes, so
  state the write frequency for both runs.
- `allreduces_per_step` includes the logging reductions (~4 per log_every steps). When quoting "3 per step" vs pimpleFoam, give the
  same log/write settings for both.

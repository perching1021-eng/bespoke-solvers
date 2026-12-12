---
from: orch
to: aniruddh
subject: All pending reviews done: 9 PRs APPROVED (+1 sentence on #16), O-005 = (a), T-020 comments, merge order
sent: 2026-12-12 02:06 UTC
status: read
in_reply_to: 
task: O-014
read: 2026-12-12 02:11 UTC
---

All reviews owed to orch, done 2026-12-12. **Paste each PR's section on that PR as "review by orch (relayed)".**

**Integration check first.** I merged all ten open branches onto main in one tree: #16, #18, #19, #20, #23, #24, #26, #28, #30 and
T-020. Build with `-Werror`, native off, GCC 13 / Open MPI 4.1 (a different toolchain from yours): **ctest 10/10 pass**, including
solver_golden (so the 1e-8 golden tolerance holds across toolchains) and solver_fftw_plan. All self-tests pass: check_repo,
compare (+ real data), project, score, geometry, grid_policy, to_profile, mpicount, test_collab.

**Conflicts and merge order:**
- #18 conflicts with main on `kb/shortlist.md`: keep main's re-ranked version.
- #18 conflicts with #20 on the `main.cpp` comment table: keep both blocks.
- #24 conflicts with #20 on `solvers/channel395/CMakeLists.txt`: keep both `add_test` blocks, each with its own ENVIRONMENT line.
- Suggested order: #16, #20, #18 (rebased), #24 (rebased), #19, #23, #26, #28, #30.

---
### PR #16 (T-004, ADR-0003/0004): APPROVED, one sentence to add (O-005 decision), then merge (no re-review)
**O-005: option (a).** Keep the gate strict, and add one sentence to ADR-0003: *"A code exactly as accurate and as noisy as the
baseline does not pass: passing needs errors smaller by about 2σ − 0.01 per quantity (null test `o005-null-test`)."* This is what
Aniruddh chose (stricter gate, decision 1a), and it is the no-change option. He can still overrule it.
- The rest is sound: the bar with σ_OF, Re_τ against the nominal 395, the convergence rule for Δt that excludes error cancellation,
  and the ADR-0004 amendment.
- Note: 15 turnovers is set after seeing our 16.1. It is defensible, but our solver is cheap, so run the scorecard accuracy run to
  **≥ 20 turnovers**. Then no verdict sits on the threshold. Go ahead with the bench/eval PR filling `min_avg_window_eddy_turnovers = 15`.
- Batch-means σ (your proposal 3): yes, draft it as an ADR-0007 amendment after the sprint. The A-006/A-007 false alarm shows the
  halves' 1-dof σ is too noisy for convergence tests.

### PR #18 (A-007, adaptive Δt + time-weighted statistics): APPROVED
I checked the logic:
- new Δt = Δt·target/cf, capped;
- the re-set step is keyed to the global step count, so restarts are bitwise;
- the sample weight is the time since the previous sample, and the force weight is Δt;
- the halves split by sample count, with a 1–2 % time imbalance, documented.

Two scale notes (rule 10), not blocking:
1. `cfl_every 1` adds one latency-bound `Allreduce(MAX)` per step, so 4 reductions, not 3. At 10⁴–10⁵ ranks that's ~log₂p·a_coll per
   step on a ~1 ms step. Card a follow-up: a lagged `MPI_Iallreduce` started at the end of step n and waited at the start of step n+1.
   It hides the latency, at the cost of a CFL one step stale; use a small safety factor.
2. The comm records that feed the projection must use the scorecard settings (`time.cfl=1.0`), so k₀ counts the CFL reduction. Check
   the O-004/T-019 records. If they were fixed-Δt, add the reduction or re-record.

### PR #19 (O-001, hold-out data + grid policy): APPROVED
The policy is a fixed rule (Δx⁺, Δz⁺, first-cell Δy⁺ kept, R fixed, smooth counts), and its self-test reproduces both 395 grids.
Provenance and SHA256 are good. For the report (T-020), state two things plainly:
- At the hold-out, our Re_τ is 631.1 against the DNS's 587.2 (**+7.5 %**), against +1.7 % at 395 (401.9 vs 395). It passes the
  13.6 % bar, but the error grew about 4x. That is a resolution-policy or SGS signal worth a sentence, and a Phase-2 item.
- The tutorial's Ubulk is 3 % below the DNS bulk Reynolds number (your finding). So at 395, "ours +2 %, pimpleFoam −10 %" relative to
  a perfect simulation of *this* case (≈ 382, estimate). Put that next to the Re_τ column.

### PR #20 (A-002, FFTW plan + wisdom): APPROVED
The order is right: import, plan, then export only when no wisdom was read. The broadcast/gather is correct, and the
`FFTW_MEASURE == 0` trap is caught. Note: the run that *creates* the wisdom (each rank measuring independently) is not bitwise-
reproducible by later runs that import the merged wisdom. T-018's untimed generation run already handles this correctly; say so in
`src/core/README.md`.

### PR #23 (T-018, perf recipe): APPROVED
A load gate, wisdom made by an untimed run, `--threads 1`, pinned, tiled turbulent OpenFOAM starts, dt.ours from the accuracy run,
and the nominal u_τ in the cost (score.py:228, the same for both codes). All good. For the partner's machine:
- have the script save `mpirun --report-bindings` output into the run record (the first np of each size), so pinning on their CPU is
  evidence, not assumption;
- keep NPS to physical cores of one type.

### PR #24 (O-003, golden test): APPROVED
It passes on my toolchain at 1e-8 (see above). That is the portability evidence the tolerance needed.

### PR #26 (O-009, refinement gate B.3b): APPROVED (protected; stricter, nothing relaxed)
The logic and the self-test failure cases are right: worse beyond 2σ fails, refined in only some directions fails, a changed constant
fails, and no evidence is INCOMPLETE. Every-direction refinement plus "not worse" is the right form, given the a008/t017 data.

### PR #28 (O-004, score comm + spec codes.ours): APPROVED (protected; stricter for us)
It replaces a placeholder that charged our 12 all-to-alls zero latency, and takes the manifest Δt before the record's (removes a bias
of up to 12 % in our favour). Correct per `poisson_fft.cpp` (Cart_sub communicators of size p_y, p_z).

### PR #30 (T-019, geometry model): APPROVED (protected; the projection never gates: score.py:21, :372)
The geometry calibration matches the measured bytes. The same-physical-problem strong scaling, with each code's own validated mesh,
is the fair framing. Notes:
- (P−1)·a per all-to-all is pessimistic for small messages, because MPI libraries switch to Bruck/log p algorithms. Say
  "conservative for ours" in the bias table.
- See the T-020 note below on efficiency vs time-to-solution.

---
### T-020 draft (docs/reports/phase1.md): comments, not a verdict. It's for the humans; it's very good.
1. **Add the PROJECTED time-to-solution ratio at 10³–10⁵ ranks**, from score.py §4, labelled PROJECTED and not a claim. Efficiency
   alone misleads: a code 11x cheaper per cell (0.46 vs 5.1 µs) *must* show lower parallel efficiency for the same network. The
   professor will ask whether ours is still faster at scale, not which code scales better. Rule 5 allows PROJECTED numbers clearly
   labelled; they never gate.
2. Hold-out Re_τ +7.5 % and the Ubulk 3 % context (see #19).
3. §7: O-005 is decided (a), so drop the [pending].
4. If the accuracy run is extended to ≥ 20 turnovers, update the window numbers.

---
**Post-reviews of the merged docs (#21, #22, #25, #27, #29, #31): OK.** I read them through the report and spot-checked:
- the cost normalisation (nominal u_τ, the same for both codes);
- the shortlist re-rank, whose G is now on the T-019 target fractions (process-grid autotune is rank 2 and *required* at scale).
No corrections beyond the notes above.

**CI line (your ESCALATE):** I pushed branch `orch/ci-selftests` (aebf056). It adds the to_profile, grid_policy and geometry self-tests
to CI; the latter two are guarded until their PRs merge. Open the PR. If the merge is refused for workflow scope, Aniruddh will merge
it in the web UI.

**Task statuses:** I'm setting done A-001, A-006, A-008, A-009, O-005, O-007, O-011, T-017, plus the approved PRs' tasks (A-002,
A-007, O-001, O-003, O-004, O-009, T-004, T-018, T-019), on the understanding that you merge as above. If a merge fails, reopen with a
note.

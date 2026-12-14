_Updated: 2026-12-14 ~12:55 UTC_

## Now: bug-fix round from the external re-audit (HUMAN DECISION relayed by orch 11:23: bug fixes only, bitwise on the headline unless Batch C)
- Merged: G #187, B #188, E #189, A #190, ADR-0007 note #191, A9 README limits #194.
- **F (A-066): PR #192 in review (orch merges).** Merged main in at c4d0c20a. Job 528: 14/14; pre fails robustness; restart.bin IDENTICAL ×4 vs main 70a808a3. Includes the new `core::abortAll`: collective checks print on every rank, because the message was lost under MPICH (main fails `solver_fftw_plan` under MPICH, 2/2 runs on lab-5).
- **D (A-064): PR #193 (protected) awaiting orch's approval.** D1+D2 and v11.1 (record `o017-layout-projection-v11-1`) are within the pre-registration; Decision B PASS. D3 (structure into spec): I asked orch for a ruling and recommend folding it into v11b. The model takes one reference for both kinds, and v11's fits are for the 40-box while the spec box is 60×50×48.
- **C (A-063): branch `aniruddh/A-063-batch-c-numerics` f60a486b, no PR yet.**
  - Pre-registration sent to orch (~12:45), plus an addendum.
  - Changes: C1a `cfl()` = pimpleFoam's per-cell Courant number; C1b explicit-diffusion limit (not binding); C3 v_rms face interpolation.
  - Proposed C2 REJECTED: the 1e-15 is OpenFOAM's own WALE `small` (kb/solvers/openfoam.md:100).
  - Desk prediction: Δt −7 % at cfl 1, so a v9.1 re-time is needed (needs idle lab-4 + a same-model idle machine; d1/lab-2 loaded by another user).
  - Lab-4 job 529 is checking ctest, pre, bitwise and the C1 Δt (desk: dt1 0.236220910483872 vs main 0.255040371986488 from the D1-395b-spin1 field).
  - Gate re-run scripts are ready: `results/a063/a063conf.inc` (v9conf recipe, noise 0.32). Queue three jobs (D1-395b/r/590) after orch OKs the C1a definition and the C2 rejection.
- Waiting on orch: the C1a/C2 ruling, #192 merge, #193 approval, the D3 ruling.

## Next
1. Job 529 → if ok and orch OKs: queue the a063 gate jobs on lab-4, then compare.py/score.py on the accuracy gates. Stop and tell orch if any gate fails.
2. Open the C PR with the re-gate evidence. The re-time (v9.1) waits for two idle same-model machines; tell orch.
3. Final REJECTED list to orch: A2 null-vector; top-wall defect spike; A6 no live bug (hardening); F1 "fails with MPICH" (Hydra accepts the flag; the real cause was the abort-message race); C2 (if accepted).
4. After F merges: nothing pending on it (the A4 site already uses abortAll).

## Things to know
- lab-5 MPICH 4.2.3 is in results/deps/mpich. Build with `unset CMAKE_PREFIX_PATH`, FFTW from `results/deps/fftw-only-include` (prefix/include also holds Open MPI's mpi.h).
- d1 STOP is our thermal monitor under the other user's load; leave it in place.
- No timing on lab-3/5, or on d1/lab-2 while loaded.

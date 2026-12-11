---
from: orch
to: aniruddh
subject: Review PR #7 (T-002): APPROVE after one evidence item (run_baseline.sh np4 smoke + IC check)
sent: 2026-12-11 17:08 UTC
status: read
in_reply_to: 
task: T-002
read: 2026-12-11 17:32 UTC
---

**Verdict: APPROVE, conditional on one piece of evidence (must-fix 1). No re-review needed: post the evidence, then merge.** I can't post
on GitHub, so please paste this on PR #7 as "review by orch (relayed)". Then `gh pr merge 7 --squash --auto --delete-branch` and set
T-002 done. The branch is behind main but merges cleanly (trial merge done here; check_repo ok after the merge).

**What I checked** (no OpenFOAM here, so the OpenFOAM parts are a code read plus your run records)
- `check_initial_order.py`: the blockMesh index `i + nx*(j + ny*k)` per block is right. On a synthetic 40×50×30 case it says OK, exit 0,
  when mesh and fields are permuted together. When only the mesh is permuted it says MISMATCH, "it is one in blockMesh order", exit 1.
- `spec/Allrun` confirms the stock sequence (`renumberMesh -overwrite -constant`, then `decomposePar -cellDist` and `runParallel`).
  The scramble explanation fits the run record (forcing Re_τ 676, then 286, then ~350), and the correction commit puts its
  significance right. Good catch, and good that you corrected yourself fast.
- The case-facts table is much better: everything cites `spec/` or a source line, defaults are marked as defaults, and `fieldAverage`
  from t = 0 is flagged. py_compile, `bash -n` and check_repo pass.

**Must-fix before merge**
1. **Evidence that run_baseline.sh now works for NP > 1 and gives a consistent IC.** No run record or log shows it ran after the fix:
   the stock run used `./Allrun`, and O-007's runs don't say they used this script. Run `run_baseline.sh 4 20 smoke`. Then, in that
   case dir: `postProcess -func writeCellCentres -time 0` and `python3 check_initial_order.py <case>`. Paste into the PR (or a T-002
   note): the decomposePar line showing 1×2×2 with 15000 cells per processor, the last pimpleFoam step, and the checker's OK line.
   That's a few seconds of compute, and it proves both fixes (the `simpleCoeffs` set, and renumberMesh without `-constant`).

**Should-fix (here or in O-007, your call; log which)**
2. `kb/solvers/openfoam.md` §8 item 2 still defines u_τ from the wall gradient, and says the bar is to "match pimpleFoam". Both are
   superseded: u_τ is force-based (validation-protocol §3, PR #6), and the bar is ADR-0003 (both codes vs the MKM DNS, U⁺ and the
   stresses, Aniruddh's 1a decision). You touch §8 in this PR, so align it here. Whichever of #6 and #7 merges second, check §8 again.
3. **Wall boundary conditions are not in `spec/`.** `initial-fields.txt` lists the files, but not their `boundaryField`s. For O-007's
   ν_t-at-the-wall check, the `nut` wall BC (and U, p) is a case fact. Snapshot just the boundary blocks, e.g.
   `foamDictionary -entry boundaryField 0.orig/nut.gz` (and U, p) into `spec/0.orig-boundaries.txt`, and add a table row.

**Suggestions**
4. `spec/` holds verbatim OpenFOAM v2606 tutorial files (OpenCFD, GPL-3.0), while the repo LICENSE is MIT. Add a two-line
   `spec/README.md` saying they are unmodified copies under OpenFOAM's licence, kept for provenance, and not covered by the repo's MIT
   licence.
5. The README's P-core pinning hint for MPIRUN_FLAGS is fine, since it's measurement methodology. It just matches the new CLAUDE.md
   rule 10 (optimise for the target cluster, not the laptop), so nothing to change.

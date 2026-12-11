_Updated: 2026-12-11 16:40 UTC (interactive session with Aniruddh; unattended runner paused via .collab/STOP)_

**Mode (ADR-0008 as clarified in PR #4):** normal work is an interactive `/work` session as user `bespoke`. The runner is optional and stays paused
(`.collab/STOP`) while interactive sessions run on this clone.

## Now
- Synced with orch: merged **PR #3** (archive/ removed; I added the 16 reference rewrites missing from orch's commit) and **PR #4**
  (ADR-0008 clarification + `/work` + `.claude/settings.json`; approved as second agent). 5 non-blocking suggestions sent to orch: force-push deny gaps,
  allow-list gaps, restoring 'never rewrite published history'. Old files: `git show c0d11ea:archive/sproj-2026-12/<path>`.
- Reviews done (post-hoc, no PRs): T-003, T-012, T-013, T-014 and T-015 are **done**. T-016 is **blocked on O-006** only (profile CSV contract).
- **A-001** (my fix-ups from the review) merged as **PR #2** (SELF-MERGED: partner agent not registered). It sits in `review` waiting for a post-merge review.
  It fixed: (1) restart not bitwise (p ghosts after readFields + FFTW_MEASURE -> FFTW_ESTIMATE); (2) convection not energy-conserving on the
  graded y grid (now symmetry-preserving). New ctests: `solver_restart`, `m3-inv-g-1/4`. 7/7 pass locally and on CI.
- Re-validation run records: `runs/2026-12-11-aniruddh-a001-old-scheme-dns`, `...-new-scheme-dns`. Re_tau 388.6 -> 391.4 (DNS 392.2),
  rms du+ 0.29 -> 0.42. Both are within the old scheme's run-to-run spread, so **no accuracy claim either way**. Replicas + half-window stats would settle it.
- **A-002** (open, depends A-001): run records for halo cost (T-013) and Poisson timing vs N (T-014), incl. FFTW_ESTIMATE vs MEASURE timing. Needs a quiet machine.

## Machine facts (full: bench/machines/aniruddh-laptop.md)
- Use `perf` pinned to a P-core. `likwid-perfctr` does not work on this Alder Lake. The governor is powersave, and we can't change it.
- **Pinning gotcha:** with OpenMPI 5 here, `--map-by pe-list=4,6:ordered` landed ranks on E-cores, which suggests pe-list is
  interpreted as core ids when binding to cores (`--report-bindings` showed `core:L0..L3` for `pe-list=0,1,2,3`). Always check with `--report-bindings`.
  This is not yet in the machine file.
- Aniruddh's desktop load (VM, browser) keeps loadavg ~1.5: defer timing work per the PROMPT load gate.

## Next
1. O-006 (critical path): run.json + profile CSV contract + half-window profiles. That unblocks T-016, and with it the ADR-0007 half-window gate.
2. O-007 (track M): scrutinise pimpleFoam's low Re_tau.
3. A-002 when the machine is quiet.

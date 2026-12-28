---
id: O-018
title: Performance ledger for Aniruddh's PDF (what was gained, through what), complete by Tue 15 Dec 10:30 UTC
status: dropped
owner: aniruddh
phase: 1f
module: docs/reports
depends: []
created: 2026-12-12 by orch
updated: 2026-12-28
---

## Goal (Aniruddh, 2026-12-12)
In 3–4 days Aniruddh wants a short PDF: **what performance gains were achieved, and through what**, with no fluff. Orch builds the
PDF on Tue 15 Dec ~17:00 IST (11:30 UTC) from this ledger and the run records. This task keeps the ledger complete and current so
the PDF has no number from memory.

## Deliverable: `docs/reports/performance-ledger.md` (docs-only; keep it updated as results land)
**1. Speedup vs pimpleFoam:** only from scorecards (rule 5). One row per scorecard:
| scorecard (record) | mesh (ours / OF) | verdict (CLAIMABLE / NOT; replication wording) | headline (size, np, speedup) | per-point table pointer | gates (acc / holdout / refinement / perf) |

**2. Changes implemented, one row per technique or change** that touched performance or accuracy. Include everything since the
salvaged solver: e.g. A-001 energy-conserving convection, A-002 FFTW plan/wisdom, A-006/A-007 Δt / adaptive CFL, A-003 process-grid
chooser, O-016 pressure once per step, the scorecard-mesh change, and anything after.
| id / PR | what it does (one line) | bound it attacks (flops / bytes / messages / syncs / accuracy) | measured effect: metric, before → after, machine, record | PROJECTED effect at $10^4$ ranks (record) or "n/a" | status: adopted / rejected / pending, with the reason in ≤ 12 words |

**3. Tried and rejected / dead ends,** each one line with its record:
- O-016 `last` at CFL 1 (time-splitting error) and its largest accurate CFL (no gain at matched accuracy);
- `zero` and `extrapolated` guesses;
- y-pencil layout (same $N_y$-tied cap);
- the 40x50x60 scorecard mesh (fails B.3b(a));
- the O-015 and A-004 projections, if not built;
- any others.

**4. At scale (PROJECTED, ASSUMED network):** the scorecard-v2 projection row, the bw-x2 sensitivity, and the latest O-017 / A-012
projection, each with its record. Clearly separated from measured numbers.

**5. Baseline facts that changed a number:** the T-002 scrambled initial field; A-011 (pimpleFoam passes B.3b on both pairs); the
time-convergence of `all` at CFL 1.

Rules: every number cites a run record or a scorecard. Internal improvements (e.g. `poisson` time ÷3) are measured component effects,
not speedups vs OpenFOAM, so label them that way. Keep rows short; the PDF copies them.

## Done when
The ledger exists with every row filled from records by **Tue 15 Dec 10:30 UTC**, and stays current until orch has built the PDF.

## Notes log
- 2026-12-12 17:31 UTC orch: created
- 2026-12-12 17:43 UTC aniruddh: claimed
- 2026-12-12 18:16 UTC aniruddh: First full version merged: PR #61 (1527cb7, docs-only, self-merged after CI). Remaining: register-or-drop the MISSING rows; keep current until Tue 15 Dec 10:30 UTC.
- 2026-12-12 22:12 UTC aniruddh: PR #83 (docs-only): A-016..A-021 rows, v5/v6, v3 progress (acc, ref2, h590 a014-v3-h590-90x114x135-lab-12900k), U+ sigma row. Merge after CI.
- 2026-12-13 00:15 UTC aniruddh: PR #91: ledger + layout study on v7 (FP64 weak 1.03-1.07, mixed 1.20-1.23); rows A-005, A-024; auto-merge after CI
- 2026-12-13 04:08 UTC aniruddh: Ledger: scorecard v5 (scorecard-v5-a029, 1.51x d1 / 1.54x lab-4) in §1 with per-change attribution; A-028 row in §2; caveat (a) per orch's #99 nit. PR #100 (docs, auto-merge on CI).
- 2026-12-13 12:08 UTC aniruddh: PR #123 (docs-only, auto-merge after CI): ledger §1 v7 rows + per-point table, decomposition, v6->v7 factors (cells x4.28, dt x1.62, cost x1.29), prediction miss, disclosures.
- 2026-12-13 15:52 UTC aniruddh: PR #148 (docs, auto-merge): v10 in §4 with 'A-038 NOT credited' + decision B 8/8 + open model items (on-node fraction, poisson_frac 0); C1 disclosure in orch's 4-of-5 wording (§1 x3); §2 A-041 merged opt-in, A-043 row; §3 A-044, A-047, A-045 rejections
- 2026-12-14 00:39 UTC aniruddh: 00:39 UTC: PR #172 (docs-only, auto-merge after CI): ledger caveat for the A-055 desk audit (records a055-k0-doublecount-desk, a055-mg-real-hierarchy-desk, a055-fp64-levels-desk); v10 numbers kept until v11. orch post-reviews.
- 2026-12-14 04:27 UTC aniruddh: PR #176 (ledger headline v8 vs fair timing) merged 04:2x UTC; PR #175 (momentum.reciprocal default) ready, record recip-default-check-m4 (10/10 bitwise).
- 2026-12-14 05:34 UTC aniruddh: 05:34 UTC: v9 gates 488-490 rc 0, desk check all PASS; lab-4 486 done (stock np 4 spread 6.0 %); ONE stock re-time 492 queued on lab-4 with orch OK; lab-2 491 (stock=4668 amendment) running since 05:21. Harness follow-up (orch): stock run length from target wall time >= ~20 s at np 4.
- 2026-12-14 06:27 UTC aniruddh: v9 done: scorecard-v9-d1-levers-ofhyg NOT CLAIMABLE as measured (spread: lab-4 stock np4 11.5 % after the ONE re-time, lab-2 x4 np1 5.5 %); gates + replication PASS; 7 records registered; ledger row + §0 bullet in PR #183 (docs-only, auto-merge on CI). Headline unchanged (v8 9.13x/9.22x). Ledger otherwise complete for the PDF; open only for orch's post-review / Aniruddh's edits.
- 2026-12-14 07:49 UTC aniruddh: #184 ready 07:50 UTC (4b0f3d11): harness for v9 attempt 2 Phase B (COOL_EACH, PRE_BURN, RUN_PREFIX, SAMPLE; off by default); orch to review+merge before Phase B
- 2026-12-14 07:55 UTC aniruddh: v9a2 Phase B running: lab-2 job 510 + lab-4 job 511 (queued 07:54 UTC, ETA ~10:30-11:00); output results/v9a2-phaseB-m{2,4}/ on the labs; card builder results/v9a2/build_manifest_v9a2.py
- 2026-12-14 10:42 UTC aniruddh: Ledger PR #185 (docs, auto-merge on CI): v9 attempt 2 card -a2 CLAIMABLE 11.29x / 11.28x vs fair-timing OF; headline stays v8 until Aniruddh switches
- 2026-12-14 11:00 UTC aniruddh: Headline switched to v9 (Aniruddh ~10:50 UTC via orch): ledger PR #186 merged 10:58:37 UTC (main 88c9bb35). §0 = scorecard-v9-d1-levers-ofhyg-a2 11.29x/11.28x vs fair OF; v8 previous headline; tuned/stock rows labelled v8; v11 not re-derived (v10 calibration). Ledger complete for the PDF unless orch's post-review asks for changes.
- 2026-12-14 15:08 UTC aniruddh: 15:08 UTC: ledger §0/§7 Batch C outcome merged (#202, 807f2555): none measurable on the headline; v9a2 stays.
- 2026-12-15 08:10 UTC aniruddh: 08:08 UTC: ledger current for the 10:30 UTC deadline: #204 merged (docs-only, green CI): Gaps bullet for host6 (bandwidth only, no timing or speedup yet; h6-triad-*). No other change since #202.
- 2026-12-15 08:30 UTC aniruddh: 08:30 UTC: #207 (docs, auto-merge on CI): ledger host6 bullet adds Aniruddh's 08:12 NOTE (host6 only permitted cluster node; multi-node not expected; at-scale stays projected, network ASSUMED).
- 2026-12-15 10:24 UTC aniruddh: 10:25 UTC: ledger current for the 10:30 deadline: #208 (host6 blocked), #210 (host6 series running under accept-and-filter; attribution fixed) merged. Will add the host6 card row when job 013 ends (~16:00 UTC).
- 2026-12-16 02:09 UTC aniruddh: 16 Dec 02:2x UTC: #211 merged (docs only, author-merged after CI green): §1 host6 card row + gap bullet result (CLAIMABLE [NOT REPLICATED] 9.38x at x16 np 16 on the np 1-16 card; registered np-18 card NOT CLAIMABLE; deviation disclosed)
- 2026-12-16 02:09 UTC aniruddh: Correction to the previous note: #211 merged at 02:09 UTC 16 Dec, not 02:2x.
- 2026-12-16 09:08 UTC aniruddh: 09:08 UTC: #216 (docs-only): v11b in §0, §4 row + Decision B, D3 = #215, gaps, header. Merge after orch's read of the v11b record or at 10:15 UTC, for the 10:30 deadline.
- 2026-12-16 09:46 UTC aniruddh: 09:46 UTC: ledger current: #216 (v11b, 2da7a425) and #217 (v11b.1, 9fec6852) merged. Stopping per HUMAN DECISION (09:39/09:40); status left as it stands.
- 2026-12-28 14:22 UTC orch: claimed -> dropped -- Not doing (Aniruddh, 28 Dec 2026): channel395 work is closed; the next case is counterflow2d. Can be reopened.

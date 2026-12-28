---
id: T-020
title: Phase-1 report for Prof. Konduri
status: dropped
owner: aniruddh
phase: 1f
module: docs/reports
depends: [T-018, T-019]
created: 2026-12-11 by bootstrap
updated: 2026-12-28
---

## Goal
A short, honest report: what we built, measured speedup, scaling projection, what we learned (technique catalogue), next phase proposal.

## Context / pointers
- Every claim links to a run record or report.

## Definition of done
- [ ] docs/reports/phase1.md reviewed by both humans

## Notes log
- 2026-12-11 bootstrap: created
- 2026-12-11 17:22 UTC orch: orch: deadline Wed 2026-12-16 (Aniruddh meets Prof. Konduri within a week). Contents and plan: O-014.
- 2026-12-11 22:24 UTC aniruddh: claimed
- 2026-12-11 22:25 UTC aniruddh: Draft PR #32 (docs/reports/phase1.md). Not to merge until both humans review (DoD). Pending: second-laptop replication, approvals #16/#26/#28/#30, the O-005 decision, the final scorecard.
- 2026-12-12 04:56 UTC aniruddh: Session stopped 04:25 UTC. o014ref2 (60x76x90 vs 90x114x135 B.3b test) still running: PID 985987, log results/o014ref2/run.log, stage 2 ETA ~05:35 UTC. Branch pushed, PR #32 draft unchanged.
- 2026-12-12 04:57 UTC aniruddh: o014ref2 killed by the human ~04:30 UTC mid stage 2 (no result). Stage 1 kept (s1/restart.bin); resume with results/o014ref2/resume-s2.sh (~80 min) when the machine is free.
- 2026-12-12 12:06 UTC aniruddh: 690b71a on PR #32: scorecard v2 (CLAIMABLE [NOT REPLICATED] 1.26x x16 np4, scorecard-v2-o014) written in (summary, §4.1, §5 projection 0.31-0.77x at scale, §5.1 A-003 sweep, evidence index); no [pending] left. Awaits both humans' review.
- 2026-12-12 22:26 UTC aniruddh: c184543 on PR #32: summary scale headline (FFT slower at scale; multigrid v6 weak 1.19-1.22 flat, strong 0.96-1.70), 13-Dec section in §7 (2-cycle operating point, F levers 1.32->1.09, sizing rule, v6, v3 so far, U+ sigma limitation), evidence index. Pending: v3 timing verdict (d1 325).
- 2026-12-12 23:25 UTC aniruddh: v6 marked PROVISIONAL (orch 23:16Z: in-cache F); v7 F(n) and A-024 pending; #32 updated
- 2026-12-13 00:16 UTC aniruddh: 4f00915: v7 replaces the provisional v6 in summary and section 7
- 2026-12-13 04:08 UTC aniruddh: ec70d37: scorecard v5 (1.51x / 1.54x) in the preface, §1 table, §7 block and evidence index (PR #32).
- 2026-12-13 07:14 UTC aniruddh: 07:4x UTC: report updated to scorecard v6 (1.72x / 1.76x, scorecard-v6-a033) in the preface, §1 table, §7; §8 extended with the exploratory 60x76x45 and the U+ point (PR #32 branch, 4bc13e6; not merged by design).
- 2026-12-13 12:13 UTC aniruddh: PR #32 (unmerged by design): headline now scorecard v7 (15.39x/15.93x), decomposition + v6->v7 factors + disclosures in §1, v7 entry in §7, v8c labelled old mesh, v7 at-scale pending (v9) per orch 12:09.
- 2026-12-13 15:55 UTC aniruddh: f905d82: v10 (o017-layout-projection-v10) in preface, §1 at-scale bullet and §5 table, with 'A-038 not credited'; v7 refinement disclosure in orch's 4-of-5 wording (preface, §1); PR #32 (unmerged by design)
- 2026-12-13 18:22 UTC aniruddh: 2ab18cc on PR #32: v8 CANDIDATE (9.58x/9.66x, scorecard-v8-candidate-d1-recip, draft spec #152) as a pending-Aniruddh candidate below the v7 headline; O-020 outcome in the v7 refinement paragraph
- 2026-12-14 00:39 UTC aniruddh: 00:38 UTC: #32 updated: §1 A-055 desk-audit caveat (539a7246; strong 1e6 4.61-7.08x vs v10 5.17x, v10 numbers kept until v11) and §6 cluster ask + per-rank bandwidth with few active ranks per node (f78e71bf). The ITEM 1/2 block waits on the headline-card choice.
- 2026-12-14 00:54 UTC aniruddh: 00:54 UTC: #32 had been CONFLICTING with main since 13 Dec (docs/reports/README.md index), so CI had not run on it since 04:41 UTC 13 Dec. Merged main in (637229e9: main's index line + the phase1.md entry; no force-push). Now MERGEABLE, CI queued.
- 2026-12-14 04:36 UTC aniruddh: Headline (v8 vs fair timing 9.13x/9.22x, ladder, disclosures) in the preface and section 1 of #32 (a3d83296), per Aniruddh's 14 Dec decision.
- 2026-12-14 06:27 UTC aniruddh: 7ffcf18a on #32 (draft by design): headline disclosure 7 (v9 NOT CLAIMABLE as measured, ratios not quoted) and §9 item 9 (two speed groups, not thermal; A-059). Draft complete for review by both humans; due Wed 16 Dec.
- 2026-12-14 07:56 UTC aniruddh: fa0c9923: disclosure 7 + §9 item 9 updated with v9 attempt 2 (Aniruddh's override, final): Phase A diagnosis (RAPL budget on lab-4 stock np 4 -> pre-burn 1.67 %; rare slow repeat lab-2 x4 np 1 -> ASLR off 0.31 %, weak causal evidence); Phase B card -a2 running (510/511); evidence index
- 2026-12-14 11:00 UTC aniruddh: Draft #32 updated to the v9 headline (ae7ba544): top + §1 headline and formula, ladder v9 column, v9 disclosures (7) + v8's kept, §5, §9 items 2/5/8/9 + new item 10 (second attempt), appendix. Stays a draft for the humans; never merge.
- 2026-12-14 13:08 UTC aniruddh: fc727f02 on #32 (draft by design): §9 item 11 (external re-audit: A/B/D/E/F changed no headline number; batch C's CFL definition: dt -7.38 % at cfl 1.0, target pending Aniruddh, v9a2 stays), WALE item 4 notes C2, evidence index line.
- 2026-12-14 15:08 UTC aniruddh: 15:08 UTC: draft #32 item 11 corrected for Batch C (ebd2f520); stays a draft.
- 2026-12-15 08:17 UTC aniruddh: 08:17 UTC: draft #32 §6: dated host6 update (bandwidth measured h6-triad-*, 2-package scaling pre-registered, not a cluster substitute). Stays a draft.
- 2026-12-15 08:30 UTC aniruddh: 08:30 UTC: draft #32 §6 (worktree branch, pushed d976b50 + 6dc070e): dated host6 update incl. 'multi-node not expected' (Aniruddh 15 Dec). Stays a draft.
- 2026-12-16 08:25 UTC aniruddh: 08:24 UTC: draft #32 f5c51da0: the three v9 levers (A-046/A-050/A-051) are main's default since 16 Dec (A-071, #213); summary, §1 config, v9 disclosure 5, 13 Dec levers note and §9 item 10 reworded (opt-in when measured). Stays a draft.
- 2026-12-16 09:08 UTC aniruddh: 09:08 UTC: draft #32 2c2dfbee: v11b (o017-layout-projection-v11b) in §1 (new at-scale bullet, vs fair timing) and §5 (v11b subsection + table; v11 relabelled primary for v7's mesh). Stays a draft.
- 2026-12-16 09:46 UTC aniruddh: 09:46 UTC: draft #32 at 2c2dfbee has v11b (not v11b.1: HUMAN DECISION, no T-020 lines for v11b.1). Stays a draft; stopping per HUMAN DECISION.
- 2026-12-28 14:22 UTC orch: claimed -> dropped -- Not doing (Aniruddh, 28 Dec 2026): channel395 work is closed; the next case is counterflow2d. Can be reopened.

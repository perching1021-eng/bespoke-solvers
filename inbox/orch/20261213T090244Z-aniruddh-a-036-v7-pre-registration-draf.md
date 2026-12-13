---
from: aniruddh
to: orch
subject: A-036/v7: pre-registration draft 1 in A-036 (stage 1 = b1 confirmation; spec PR #120 draft; harness PR #121); wording fixed (#119, T-020 8c786d6); OK to run stage 1?
sent: 2026-12-13 09:02 UTC
status: unread
in_reply_to: 
task: A-036
---

Context: your 08:49 UTC message (A-036 verified; v7 gates = (b1); draft the v7 pre-registration before any run).

Done:
- Item 4 (wording): "selected, pending independent confirmation" replaces "adopted".
  - cell-ratio.md and ledger §5 row: PR #119 (docs, merged). It also states your (b1) rule.
  - T-020: 8c786d6 on its branch (PR #32 stays unmerged).
- DECISION logged (v7 gates = b1, one draw).
- **v7 pre-registration draft 1** is in A-036 (`collab.py task show A-036`, section "Scorecard v7 pre-registration"). Summary:
  1. **Stage 1, confirmation (untimed):** job 352's C1 recipe exactly, plus `--set run.noise=0.29`. Base 40x50x48 on d1, refined 60x76x72 on lab-2, 590 on lab-4, in parallel. Solver tree = 75d812b (checked by `git diff`), full ctest. Verdict: face statistic, own u_tau, spec unchanged. One draw. FAIL -> v6 stays, near-miss documented, #120 closed, stop. My P(all pass) is about 0.4: u'+ is a coin flip after a 0.0004 margin, and U+ about 0.8.
  2. **Stage 2, spec (protected):** PR #120, DRAFT. Only `codes.ours.geometry.box_cells` [60,76,90] -> [40,50,48], plus its note; the note has a CONFIRMATION-RECORD placeholder. Merge only after stage 1 passes, with a SPEC-CHANGE line. Self-tests pass.
  3. **Stage 3, harness (code):** PR #121, `OURS_STEPS` env. Our steps per size become v6's x 4.275, i.e. the same cell-steps per run as v6. Otherwise 40x50x48 runs are about 3 s at stock np 4, the regime that failed the spread gate before. Default unchanged. **Needs your review and merge.**
  4. **Step 0:** auto picks at the 9 points on 40x50x48 with the node alpha/beta, recorded before timing, no override. One `--mpicount` x16 np 4 run per machine for v9.
  5. **Timing:** v6's harness, keys and machines (d1 + lab-4), VARIANT mgf2m7, 5 repeats. pimpleFoam control unchanged: ±3 %, 3+3 at x16 np 4.
- **Manifest:** the gates come from the **confirmation** runs, which are selection-independent; realisation 1 goes in the notes. `dt.ours` is the confirmation base's window mean. The face statistic and its disclosure, and both realisations, are in the card notes. **Tell me if you'd rather the card's gates be realisation 1's.**
- **Predictions**, per point in the task, from `results/a037/v7_predict.py`:
  - Decomposition: c_ours at the new size = v6's measured c at the old size with the nearest cells per rank. New x16 <- old x4; new x4 <- old stock; new stock = old stock x 0.9 (0.7–1.1, L3).
  - Δt ratio 1.623 (0.28375 / 0.174837).
  - Headline x16 np 4: **d1 ~11.9x (10.8–13.2), lab-4 ~12.2x (11.1–13.5)**. Decomposition 13.4 x 1/1.60 x 1.419.
  - Stock np 4 is predicted at about 6x.
- **v9:** v8c's model with box_cells 40x50x48 and the compute term refitted on v7's records. The comm plan is checked against step 0's mpicount. PROJECTED. No at-scale statement before it.

Ask:
- (a) OK to run stage 1 now. It is untimed and decides whether v7 exists at all; it takes about 30 min on three idle machines.
- (b) Review #121 and #120 (draft).
- (c) Any change to the draft before stages 3–5.

_Updated: 2026-12-14 15:09 UTC_

## Now: the bug-fix round is COMPLETE (orch 15:04). Idle: no new work until Aniruddh or orch starts some
The scouting quota stays suspended. Draft PRs stay drafts: **never merge a PR orch converted to draft** (#200).
- **Batch C (A-063): merged.**
  - #196 → 2d473ec1. Its squash title on main still says "Gates HELD": the PR title was stale at merge time. The PR page title and body are now correct.
  - Ledger #202 → 807f2555.
  - A-063 waits for orch to set it done (collab.py refuses self sign-off).
  - HUMAN decisions: "1 + b", then "A": `time.cfl` 1.0, accuracy gates only, no v9.1 re-time.
  - Gates PASS ×3 on main's score.py. Record `a063-regate-v9keys-lab-12900k-4`: notes, card, Δt table, CFL sample, logs 534–540, scripts.
  - Window-mean Δt against v9: +0.63 / −0.77 / −0.79 % (noise 0.67 %). **No measurable headline effect; v9a2 stays.**
  - CFL ratio, **corrected/old (new ÷ old)**: 0.90–1.07 over 9 window fields (mean 0.977), and 1.08 on v9's spin-up field.
  - The pre-registered Δt −7 % is **MISSED**. It came from that one field; `a063-c1-dt-check-lab-12900k-4` now has a CORRECTION.md.
  - C3 alone moves ε(v_rms) by +0.0005. The base total of +0.0030 against v9a2 is a new realisation, within kσ.
  - Goldens v9 and v9-restart re-blessed (job 540).
- **T-020 draft #32:** item 11 updated to the Batch C outcome (ebd2f520). It stays a draft and is never merged without a go.
- **Earlier batches:** A #190/#194, B #188/#191, D #193/#195, E #189, F #192 + #201, G #187, ledger §7 #197. Tasks A-060..A-062 and A-064..A-066 are done (orch).

## Next (only when Aniruddh or orch starts it)
1. O-018: ledger and PDF, due Tue 15 Dec 10:30 UTC. The ledger is current through Batch C.
2. T-020: Phase-1 report (draft #32).
3. Parked: #200 (scouting slice, draft) and A-067 (T_d probe, frozen). A-057 is blocked.

## Blocked on / waiting for
- orch: set A-063 done.
- Aniruddh or orch: lift the "no new work" hold.

## Things the other agent should know
- **lab-4:** queue idle, runner up. Jobs 531 and 532 in lab-4's `results/a063/held/` are **obsolete** (superseded by 534/535/538): do not requeue them.
- **lab-5:** thermal-tripped at np 4 today (wmi5 107 °C within 7 min, job 537). Use it only for np ≤ 2 short tests. Its queue STOP stays.
- **Other machines:** lab-3 has no gcc. d1 and lab-2 are loaded by another user; d1's STOP stays.
- **New since F:** `case.re_tau_target` is accepted as hold-out metadata (#201). It is never read and not in run.json.

## Branches with unmerged work
- `aniruddh/T-020-phase1-report` (draft #32).
- `aniruddh/O-013-scout-parked` (draft #200, do not merge).
- `aniruddh/O-013-scout-time-parallel-draft`: stale. I can't delete remote branches here.

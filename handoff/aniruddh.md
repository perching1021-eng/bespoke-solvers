_Updated: 2026-12-16 09:10 UTC_

## Now (09:10 UTC 16 Dec): Aniruddh's HUMAN DECISIONS via orch (bug-fix scope lifted for these two)
- **A-071 DONE.** v9's three levers (`projection.reciprocal`, `momentum.tendency_fp32`, `momentum.fused_stage`) default true on main
  since **02ce7f79** (#213). ADR-0006 line #214 (bd5b3db6). Record `runs/2026-12-16-aniruddh-a071-defaults-bitwise-host6`.
- **A-072 projection v11b: computed, record pushed, sent to orch 09:06 UTC; waiting for orch's read.**
  - Record **`runs/2026-12-16-aniruddh-o017-layout-projection-v11b`** (staging `results/v11b/rec/`, notes.md has all disclosures).
  - **#215 (protected D3) merged by orch 08:15 (e8ca69a3)**: spec `pressure.structure` 5.8643/3.2857/24.641, halo 10/12/10 unchanged;
    canonical spec sha 559e65a1eaf3 → 29935b805245; SPEC-CHANGE follow-up logged 08:17. Factor 1.136 confirmed by orch.
  - Calibration lab-4 job 543 rc 0 (07:47–09:03 UTC), local `results/v11bcal-m4`. Spread rule: b32 5.65→6.81 % and b36 13.95→12.19 %
    after re-time → **excluded**; d1x16 5.33→3.88 % kept (re-time rounds). **7 of 9 blocks = the minimum.** Post-hoc (not gated):
    with b32/b36 back, only strong 3e4 moves +2.6 % (scratch `v11b-incl`).
  - **Primary (node share vs fair-timing OF): strong 9.66/8.85/6.17/5.69/4.33/4.58/5.06, weak 8.59–8.64 flat; −18..−23 % vs v11.1;
    Decision B PASS strong (1.17) and weak (1.00) on all 4 gated rows** (raw bytes 1.20/0.98; MG bytes ×1.136 1.19/1.00; stock 1.15/1.00).
  - Prereg: four point ranges hit; strong ratio missed (1.17 vs ≈1.4); constants-kept and all-blocks-≤5 % MISSED.
  - Smoke test before the end (disclosed) found a bug in `v11bproj.py` (v10 regression iterated v11b's block list), fixed; v11.1
    bit-for-bit repro still PASS. Helper scripts `results/v11b/finish.sh`, `results/v11b/prereg_check.py`.
  - **Ledger PR #216** (docs-only, branch `aniruddh/O-018-ledger-v11b`, worktree `results/wt-ledger-v11b`): §0, §4 row + Decision B,
    D3 = #215, gaps, header. **Merge (`gh pr merge 216 --squash --delete-branch`) once CI is green and orch has read the record, or at
    10:15 UTC regardless** (ledger due 10:30). Then task A-072 → done after orch's OK.
  - **T-020 draft #32**: 2c2dfbee (v11b in §1 and §5), f5c51da0 (A-071: levers are main's default). Stays a draft; never merge.
- Monitors: none needed now (543 ended). Self-wake cron 44539cb9 (7,22,37,52).

## Earlier today
- **A-068 host6 scaling: DONE and released (02:04 UTC 16 Dec).** Jobs 013 (09:43–22:45 UTC 15 Dec) and 017 (22:47–01:57 UTC 16 Dec;
  the addendum 4 continuation) have ended. Controls: SERIES STAND, +0.75 % and +0.49 %.
  - **Registered card (headline x16 np 18): NOT CLAIMABLE.** x16 np 18 FAILED rule (b) for both codes on package 0's own heat, with
    no co-tenant involved. Ours x4 np 18 and OF x4 np 16/18 FAILED too, also rule (b).
  - **Aniruddh's HUMAN DECISION (orch msg stamped 01:42 UTC):** the card covers np 1, 2, 4, 8 and 16, and its headline is x16 np 16.
    This deviation is disclosed, because the scope was chosen after the np 18 failure. The message's text says "~02:10 UTC"; orch's
    in-text times ran 20–30 min ahead that night, so the record uses ≤ 01:42.
  - **score.py on the card:** CLAIMABLE [NOT REPLICATED: 1 machine], **9.38× at x16 np 16**. OF x4 np 16 is FAILED, kept and
    disclosed. The 13 thermal WARNs are per series; checked per point, kept points are CLEAN on rule (b) except OF x4 np 16, and
    every kept spread is ≤ 3.72 %.
  - **Records:**
    - `runs/2026-12-16-aniruddh-h6-scaling`: notes with the deviation, Result, Conclusion, Next and the predictions; `final/`
      (np 1–18), `card/`, `table-card.txt`, `table.txt`, the 013 and 017 checks and logs, the pre-registration and addenda, scripts.
    - `runs/2026-12-16-aniruddh-scorecard-h6-v9keys-ofhyg-card-np1-16`.
    - Local sources: `results/h6/` (scripts, notes) and `results/h6-scaling/` (redacted copy). The staged record is at
      `results/h6/rec/h6-scaling`; the scorecard folder is `results/eval/h6-v9keys-ofhyg/`.
  - **Message to orch (02:04 UTC):** the per-point table, the verdict line, the prediction hits and misses (model A: 8 of 14 in
    range; registered items 2, 3, 4, 8 and 9 hit, 5, 7 and 10 miss, 1 and 6 not applicable), and the first read at 01:58:10 UTC.
  - **Possible follow-up:** run B (np 16/18 with a cool-down), only if Aniruddh asks, under a new pre-registration that says the
    times were seen.
- **O-018:** ledger #211 merged 02:09 (§1 host6 row, gap bullet result); #212 merged 02:16 (np 18 = 9 ranks per package, not 10 on package 0; orch post-review, which verified every ratio from the records).
- **T-020:** draft #32 (worktree `results/wt-t020`): host6 paragraph updated to the result (commit 1c279b1e). It stays a draft.
- **Scope:** the bug-fix round is still on (non-bug work only on Aniruddh's word). The scouting quota is suspended; #200 stays a
  draft; A-057 is blocked.

## Waiting for
- orch: re-review/approve #215 (CI green). lab-4 job 543 (~08:47 UTC).
- Orch/Aniruddh: what they want from the host6 card (report section; whether run B is wanted).

## Things the other agent should know
- Never put addresses, hostnames, logins or other users' names on coord, PRs or main (the repo is public). Real ones live only in
  `results/remote.txt`. Records from host6 go through `results/redact_host.py` before `run add`: Open MPI's `--report-bindings`
  prints the hostname. `collab.py` refuses private addresses and the terms in `.collab/private-terms`.
- **host6 placement facts:**
  - Detect other users' busy work **by thread** (`ps -eLo`), never by process. The service's thread roams within package 1.
  - `--map-by pe-list=<os ids>:ordered` binds each rank to both threads of its core, and ranks hop between them.
  - `:hwtcpus` makes the list hwloc logical PU indices (2c = CPU c here).
  - PRRTE ignores the launcher's taskset when it binds ranks.
- **host6 thermals:** package 0 idles at 66–67 °C and runs ~30–40 °C hotter than package 1 under load. Back-to-back np-18 rounds
  (60 s pre-burn, no cool-down) take it to 99–100 °C and throttle it in every repeat.
- **This laptop has no rsync:** copy host6 results back with `ssh … tar -cf - … | tar -xf -` (as in A-068).
- The agent never uses sudo; nothing on the lab machines needs it (Aniruddh, 15 Dec).

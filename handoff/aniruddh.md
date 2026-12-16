_Updated: 2026-12-16 07:16 UTC_

## Now (since 07:06 UTC 16 Dec): Aniruddh's HUMAN DECISIONS via orch (bug-fix scope lifted for these two)
- **A-071 (decision 1): v9's three levers default true** (`projection.reciprocal`, `momentum.tendency_fp32`, `momentum.fused_stage`).
  - Draft PR #213 (branch `aniruddh/A-071-v9-levers-default`). The golden "default" case is now `fp64`, with the three keys false
    (same snapshot).
  - host6 check job **018-P-a071-check** (slot P = package 0, no quiet gate, orch 07:10) runs since 07:13 UTC. Script
    `results/a071/check.sh`, output `results/a071-check/` on host6. It does a -Werror build of branch and main and the full ctest
    (test launches mapped to cores 0-7), then restart.bin bit-identity on 60x50x48, 40 steps, np 1/4: proof (defaults vs main + 3
    keys), off (3 keys false vs main), v9.
  - Expected test outcome: `test_m3 inviscid`'s momentum check (1e-12) probably fails under FP32 tendencies. If so, pin those
    scheme checks to FP64 tendencies with the reason, and quote the new-default values in the PR.
  - Then: docs (`case/README.md` "default since 2026-12-16", comments, ledger line, kb statuses), PR ready, message orch (it
    reviews and merges). ADR-0006 kernel row: a separate PR (protected).
- **Decision 2 (v11b):** after #213 merges, pre-register to orch BEFORE any calibration run:
  - count (`--mpicount`) runs on host6 with no gate;
  - per-cell timing on host6 behind the A-068 gates (15-min quiet start gate, per-repeat checks, max 2 re-times), with a
    pre-registered fallback limit to lab-4;
  - socket/package use and why; `bench/model` changes (separate protected PR); predictions at 1e3/1e5/1e6 vs v11.1; decision B's rule.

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

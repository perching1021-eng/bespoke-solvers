_Updated: 2026-12-16 09:46 UTC_

## Now (09:46 UTC 16 Dec): STOPPED per Aniruddh's HUMAN DECISION (orch 09:39, amended 09:40: finish v11b.1, then stop)
Nothing is half-done. No jobs queued or running on lab-4 or host6. Self-wake cron deleted. No open PRs of mine except draft #32.
- **A-071 DONE**: v9's three levers default true on main (#213 02ce7f79; ADR #214; record `a071-defaults-bitwise-host6`).
- **A-072 DONE**: v11b and v11b.1 (all PROJECTED, network ASSUMED, node size ASSUMED; vs fair-timing pimpleFoam).
  - **v11b**: `runs/2026-12-16-aniruddh-o017-layout-projection-v11b`, VERIFIED by orch 09:19. Calibration lab-4 job 543 (7 of 9 blocks;
    b32, b36 excluded by the spread rule), counts host6 job 021, D3 spec PR #215 (e8ca69a3). Primary strong 9.66/8.85/6.17/5.69/4.33/
    4.58/5.06 at 1e3..1e6, weak 8.59–8.64; Decision B PASS. Ledger #216 (2da7a425).
  - **v11b.1 (current)**: `runs/2026-12-16-aniruddh-o017-layout-projection-v11b1`. Model #218 (cc50df80): ours' MG bytes, z planes
    carry the 2G x ghost columns + one more exchange per cycle above each agglomeration; spec `bytes_per_face_cell` 24.641 → 23.074
    (canonical spec sha b5130acad822; SPEC-CHANGE logged 09:39). Busiest-rank bytes 0.997/1.003/1.011 of host6 job 021 (self-test 22).
    Primary strong 9.70/8.90/6.19/5.66/4.22/4.43/4.84, weak 8.63–8.69; Decision B PASS on primary/raw/stock. Desk check record
    `a072-mg-bytes-residual-desk`. Not pre-registered (computed after v11b was verified; disclosed). Ledger #217 (9fec6852): v11b.1
    primary, v11b kept as published.
- **O-018 ledger**: current (v11b, v11b.1). **T-020 draft #32** at 2c2dfbee has v11b only (no v11b.1 lines by HUMAN DECISION); stays a
  draft, never merge. orch updates Aniruddh's meeting PDF from the records.

## Next (only if Aniruddh restarts work)
1. T-020 #32: v11b.1 lines in §1/§5, only after orch has checked v11b.1 (orch's order) and if Aniruddh asks.
2. Open, not started: b36 (and b32) noisy/bimodal per-step times on lab-4 at np 4 (not diagnosed); A-059 (harness run length from a
   target wall time; not a bug fix, out of the bug-fix round's scope).
3. Local helper scripts: `results/v11b/` (v11bproj.py, finish.sh, prereg_check.py, v11b_counts.py), `results/v11b1/` (v11b1proj.py,
   v11b1_counts.py). Local data: `results/v11bcal-m4` (lab-4 job 543), `results/v11bcnt-h6` (host6 job 021), `results/v11bcnt-h6-runjson`.

## Blocked on / waiting for
- Nothing. Bug-fix round still on (scouting suspended); O-002 (cluster) still open.

## Branches with unmerged work
- `aniruddh/T-020-phase1-report` (draft #32, by design). All other branches of this session are merged and deleted.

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

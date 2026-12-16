_Updated: 2026-12-16 08:03 UTC_

## Now (08:03 UTC 16 Dec): Aniruddh's HUMAN DECISIONS via orch (bug-fix scope lifted for these two)
- **A-071 DONE.** v9's three levers (`projection.reciprocal`, `momentum.tendency_fp32`, `momentum.fused_stage`) default true on main
  since **02ce7f79** (#213, orch-merged 07:52). ADR-0006 line #214 merged (bd5b3db6). Record
  `runs/2026-12-16-aniruddh-a071-defaults-bitwise-host6` (host6 jobs 018-020: bitwise ×3 IDENTICAL, ctest 14/14). Task done (--force per orch).
- **A-072 projection v11b (claimed).** Pre-registration `results/v11b/prereg-v11b.md` (+ addendum 07:26), orch OK 07:28.
  - **lab-4 job 543** (calibration; replaces 542, which I stopped at 07:46 because its long runs were 7.4-9.6 s < the registered
    >= 10 s; orch accepted 07:52; 542's partial output is `results/v11bcal-m4-stopped542` on lab-4, NOT used, disclose in the record).
    543 started 07:47:40 UTC, 10/45 long runs at 08:01, ~72 s each → ends ~08:47 UTC (+~6 min per re-timed block). Output
    `results/v11bcal-m4` on lab-4 (host4 in results/remote.txt): `main/<block>-{long,short}-r<r>/record/record.json`,
    `spread-main.txt`, `spread-retime.txt` (if any), job log `results/queue/logs/543-X-v11bcal-m4.log`.
  - **host6 job 021 counts: done**, local `results/v11bcnt-h6`. Analysis `results/v11b/v11b_counts.py` → `results/v11b/out/structure_constants.json`.
    FINAL method (orch's review): step plan = the code's 10 exchanges (10 edge + 12 face planes; unchanged by v9 levers);
    multigrid = busiest Isend − plan, over 6 cycles. Msgs 1.015/1.029/1.028, bytes 1.063/0.995/0.911 → **refit 5.8643 / 3.2857 / 24.641**.
    np 64 bytes residual after refit **×1.136** (measured/model). The "7 exchanges" of my first analysis was wrong: the MG makes one
    inter-cycle FP32 phi exchange per solve (only with ≥ 2 cycles; 4 msgs per solve at every np, mean bytes 87200/44000/22400),
    which the linear 2c1 − c2 split put into the step.
  - **PR #215 (protected D3)**: branch `aniruddh/A-072-d3-structure-spec`, head 1361202b, CI GREEN. Spec gets `pressure.structure`
    (5.8643/3.2857/24.641, fp64_shift_below 0.2717783108687206, k0 global, share node, reference per kind strong mesh 7680x6144 /
    weak block 120x96); notes corrected; `geometry.for_kind`; single-record `a0` from mpicount functions; score.py self-test records
    carry a0=4. Main merged in (no force push allowed). Re-review requested from orch at 08:02 (msg) — wait for approve, then merge
    (`gh pr merge 215 --squash --delete-branch`).
  - **`results/v11b/v11bproj.py`** (copy of v11.1's with `V11B_MODE`): `V11B_MODE=v111` reproduces v11.1 bit for bit (16 rows × 7
    points; log `results/v11b/v111repro.log`). v11b mode (default): BOX 60x50x48, DT 0.229784532, spans `results/v11b/v11b_span.json`
    (strong 1.000-1.069, weak 1.000), blocks b8..b96 + d1x16 (240x192), per-block median round over 5 rounds (re-timed: rounds
    6-10; still > 5 % → excluded; < 7 blocks → assert), REF strong 7680x6144 / weak 120x96, constants + halo from
    structure_constants.json, rows: **primary = node share vs fair-timing pimpleFoam**, raw bytes (fair), stock timing, **MG bytes
    ×1.136 at p >= 64 sensitivity (orch 07:52; Decision B on it; say the residual grows with np so the true under-count at 1e5-1e6
    may be larger)**, k0(p) loglin/power (fair). Decision B on the first 4 rows. Table vs v11.1 (fair↔v11 fair, stock↔v11 primary).
    It reads calibration from LOCAL `results/v11bcal-m4/main/...` → scp it from lab-4 first.
  - **Told orch** the factor is 1.136 not 1.124 (their figure came from the superseded split); if they insist on 1.124, change it.
  - **Next after 543:** (1) fetch `results/v11bcal-m4` from lab-4 (records, spread files, job log); check spreads (rule: (max−min)/median
    ≤ 5 % per block); (2) `python3 results/v11b/v11bproj.py` → `results/v11b/out/proj.md|json`; (3) compare with the prereg predictions
    (strong 1e3 9.6 [8.6,10.6]; weak 8.5 [7.6,9.4] flat; strong 1e5 3.6 [3.0,4.6]; strong 1e6 5.0 [4.2,5.6]; Decision B strong PASS
    ≈1.4, weak PASS; constants kept P 0.7 → MISSED (refitted); all blocks ≤ 5 % P 0.6); (4) record: staging dir `results/v11b/rec/`
    (prereg, scripts incl. 021/542/543 job files, v11bproj.py, v11b_counts.py, v11b_span.py/json, structure_constants.json, counts-h6/,
    v111repro.log) + add the calibration records, proj.md/json, notes.md (deviation: 542 stopped; first-analysis 7-exchange error and
    its correction; np 64 bytes residual; PROJECTED, network ASSUMED) → redact (`results/redact_host.py`) → `collab.py run add
    results/v11b/rec --slug o017-layout-projection-v11b`; (5) report to orch next to v11.1 with deltas, labelled PROJECTED;
    (6) ledger line (docs PR) + T-020 draft #32 line.
  - Monitors may have expired after the compaction; re-arm a watch on lab-4 job 543 (`results/queue/logs/543-X-v11bcal-m4.log`, `.rc`).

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

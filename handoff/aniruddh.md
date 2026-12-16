_Updated: 2026-12-16 07:46 UTC_

## Now (since 07:06 UTC 16 Dec): Aniruddh's HUMAN DECISIONS via orch (bug-fix scope lifted for these two)
- **A-071 (decision 1): v9's three levers default true** (`projection.reciprocal`, `momentum.tendency_fp32`, `momentum.fused_stage`).
  - **PR #213 READY, task in review (07:38 UTC); orch reviews and merges.** Commits: bc7667e8 (the flip, golden `default`→`fp64`),
    4deea94a (FP64-property checks pin `momentum.tendency_fp32=false`, docs/ledger/kb), 9a52730f (the restart check compares
    precision keys with true/false as 1/0: a default prints `1`, a `--set` prints `true`, which gave a false "not a bitwise
    continuation" after the flip).
  - host6 jobs 018/019/020 (one per commit; package 0): all 6 restart.bin pairs IDENTICAL each time (proof/off/v9 × np 1/4);
    ctest 14/14 on 4deea94a and 9a52730f; job 020's 4 restart-warning cases PASS. GitHub CI green.
  - Evidence: `results/a071ev/` (redacted, with notes.md). **The coord record `a071-defaults-bitwise-host6` is NOT pushed:** the
    `collab.py run add` call was held by the tool permission check. The PR body carries the evidence (tables, md5s).
  - After #213 merges: merge **#214** (ADR-0006 line; orch approved 07:28), set A-071 done.
- **A-072 (decision 2): projection v11b.** Pre-registration `results/v11b/prereg-v11b.md` (to orch 07:22, addendum 07:26: OF count
  re-run dropped since `a055-k0p-m2` is already fair timing; `mg_max_cycles=1` discriminator). **orch OK 07:28** (each block's
  median over its own rounds; `v11bproj.py` must go into the record).
  - **lab-4 job 542** (calibration, main f2e2835a + v9 keys + 3 keys, v9a2 method, 5 rounds, spread rule) started 07:31:19 UTC,
    about 1 h; output `results/v11bcal-m4` on lab-4 (bundle `results/v11b.bundle`).
  - **host6 job 021** (counts) DONE 07:38: MG sends/cycle 126/132/136 (model 0.998–1.014), bytes 1.019/0.960/0.885 → constants
    **refitted** per the rule (5.9643/3.2857/25.635; np 64 bytes still −11 %, disclosed). Non-MG halo = **7 exchanges** per
    neighbour (v7: 10), fitted 11.958/8.573 planes. Local copy `results/v11bcnt-h6`; script `results/v11b/v11b_counts.py` →
    `results/v11b/out/structure_constants.json`.
  - **PR #215 (protected, D3), awaiting orch:** structure + halo plan into spec.json, `geometry.for_kind`, single-record `a0`
    (score.py self-test records carry it). `SPEC-CHANGE:` logged.
  - `results/v11b/v11bproj.py`: `V11B_MODE=v111` reproduces v11.1 bit for bit (16 rows × 7 points). v11b mode is wired (D1 box,
    spans `v11b_span.json`, Δt 0.229784532, refitted constants, measured halo plan, fair primary, the v11.1 comparison table).
  - **Next:** when 542 ends, fetch `results/v11bcal-m4`, check spreads/re-times, run v11bproj (v11b mode), and build the record
    `o017-layout-projection-v11b` (scripts + inputs + counts + calibration notes). Report to orch next to v11.1, labelled
    PROJECTED. Then the ledger and T-020 lines.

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
- orch: review/merge #213; approve #215; then v11b's numbers after job 542.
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

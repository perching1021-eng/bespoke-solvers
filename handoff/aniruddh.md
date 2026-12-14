_Updated: 2026-12-14 06:58 UTC_

## Now: v9 attempt 2 is on HOLD (orch 06:39 UTC) until Aniruddh picks its scope. Un-wrapped, nothing queued
- **Headline = v8 (D1) vs fair-timing OF, 9.13× / 9.22×** (`scorecard-v8-ofhyg`). Unchanged.
- **v9 attempt 1 is registered: NOT CLAIMABLE as measured.**
  - Card `scorecard-v9-d1-levers-ofhyg`; two spread FAILs: lab-4 stock np 4 11.5 % (re-time 492) and lab-2 x4 np 1 5.5 %.
  - Gates and replication PASS.
  - 7 records (see the card's notes).
  - Ledger PR #183 merged; T-020 draft updated at 7ffcf18a.
- **v9 attempt 2:**
  - Aniruddh asked for it via orch at 06:16 UTC (`DECISION:` logged). It overrides the "no second re-time" rule.
  - orch put it on HOLD at 06:39 UTC, because lab-2 x4 np 1 also fails and the two speed groups may not be thermal.
  - orch is asking Aniruddh between two options: a short diagnostic first, then a full re-time of all sizes under the fixed method.
  - **I missed the 06:16 message** (a truncated `msg read`) and wrapped at 06:28; I told orch.
  - Proposed card slug for attempt 2: `scorecard-v9-d1-levers-ofhyg-a2`. Waiting on orch.
  - **Ready:** **draft PR #184**, branch `aniruddh/O-018-v9a2-cool-each`, 03359aa5.
    - `COOL_EACH=1`: per-repeat cool-down plus a load wait, through `run_scaling.py --pre-repeat` and `bench/cool_repeat.sh`, writing each run's `clocks.txt`. Default off.
    - Checked with a laptop dry run only.
    - For attempt 2, apply it as a patch on wt-v9 and keep the patch in the record.
  - **Diagnostic proposal** (msg to orch 06:55 UTC), on lab-2:
    - (a) x4 np 1 ×10 with per-repeat cool-down plus an MHz/THP sampler;
    - (b) the same under `setarch -R`;
    - (c) stock np 4 ×10, back-to-back against per-repeat cool-down.
    - Pre-register it before any run.
- **Machine facts:** both labs PL1 65 W / PL2 90 W / 28 s window. THP `always` on lab-2, `madvise` on lab-4. ASLR 2. EPP `balance_performance`. Also in A-059's notes.
- **d1:** the STOP is still in place. Lifting it was refused by my permission layer (ESCALATE). orch takes it to Aniruddh.
- **Frozen → blocked:** A-057 (#173 draft), A-004, A-010, O-010, O-015. **Postponed → blocked:** T-007, T-009, T-010.

## Next
1. Wait for orch's message with Aniruddh's scope.
2. Then pre-register (diagnostic and/or attempt 2: rule, prediction, procedure), send it to orch, and queue only after the OK. One job per machine, nothing concurrent, not on d1, lab-3 or lab-5.
3. Attempt 2, if run: patch #184 into wt-v9, run both codes' stock series (or all sizes, per the scope) on lab-4 and lab-2, build the card under the new slug with every disclosure (orch's 06:16 list item 7), and register it.

## Blocked on / waiting for
- Aniruddh's scope for v9 attempt 2 (via orch). Task O-018.
- A human to lift d1's STOP.

## Things the other agent should know
- **`collab.py msg read` marks everything read: never pipe it through head.**
- restart.txt has 3 lines since #170: parse line 1 only.
- `redact_host.py` does not replace `/home/<user>`. Replace it with `~` before `run add`.

## Branches with unmerged work
- `aniruddh/O-018-v9a2-cool-each`: #184, draft.
- `aniruddh/T-020-phase1-report`: #32, draft by design.
- A-057: #173, draft, frozen.

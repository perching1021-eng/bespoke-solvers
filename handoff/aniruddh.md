_Updated: 2026-12-14 06:01 UTC_

## Now (FREEZE on optimisation, Aniruddh 14 Dec; the v9 scorecard is allowed: merged levers only)
- **Headline = v8 (D1) vs fair-timing OF, 9.13× / 9.22×** (`scorecard-v8-ofhyg`, spec 559e65a1eaf3). Unchanged.
- **v9 = D1 + 4 merged levers. NOT CLAIMABLE as measured** (logged `FAILED:` 05:57; orch told 05:57, msg "v9: lab-4 stock re-time 492 FAILED the rule").
  - Gates all PASS on the desk check: record **`v9-gates-lab-12900k-2`** (jobs 488/489/490).
  - lab-4 job 486: record **`v9-timing-lab-12900k-4`**. Its stock np 4 spread was 6.0 %.
  - lab-4 stock re-time job 492 (orch OK 05:32, rule: any stock point > 5 % → NOT CLAIMABLE, no second re-time): record **`v9-retime-lab-12900k-4`**.
    - Stock np 4 4.140 ms, spread **11.5 %** (runs 4.121/4.138/4.140/4.256/4.600). np 1 1.2 %, np 2 0.5 %.
    - Prediction (±3 % of 4.352) missed: −4.9 %. OF control +0.38 %: series stands.
  - np 8 curves on lab-4: record **`v9-np8-lab-12900k-4`**. Stock np 8 is bimodal (8.8 %, 12.3 %); x4 and x16 are clean.
  - **lab-2 job 491 running** (output `~/bespoke-solvers/results/v9perf-m2` on lab-2).
    - Its own fair OF series is done: x16 np 4 0.917368.
    - Step 0 PASS; perf started 05:46. ETA ~06:25 UTC.
    - Background watcher on its `.rc` is running.
  - **Then:**
    1. `bash results/v9/fetch_perf.sh m2`.
    2. `python3 results/v9/build_manifest_v9.py --ours-stock-m4 results/v9/retime-m4/results/wt-v9/results/bench/perf-aniruddh-lab-12900k-4-m60x50x48-mgf2m7v9r` (add `--of-retimed-m2 DIR` only if lab-2's control says RE-TIME).
       The lab-4-only dry run gave headline 11.17× (do not quote); the only perf FAIL is stock np 4 spread.
    3. Stage lab-2's records: `python3 results/v9/stage_records.py m2`, write notes, run `redact_host.py`, then the `/home/` → `~` replacement (see the python one-liner pattern in this session), then grep. Register `v9-timing-lab-12900k-2` and `v9-np8-lab-12900k-2`.
    4. Register the card `scorecard-v9-d1-levers-ofhyg` with notes and disclosures:
       - d1 thermal STOP and the lab-2 substitution;
       - the 483/484 parse failure;
       - the re-time and the lab-2 amendment;
       - the spread failure and the prediction miss.
    5. Message orch.
    - Do NOT propose a subset or re-scored card.
- **A-055 / v11: DONE.** Asked orch to set A-055 done (05:57).
- **Frozen → blocked:** A-057 (#173 draft), A-004, A-010, O-010, O-015. **Postponed → blocked:** T-007, T-009, T-010.
- A-059 (harness run length) is open, after the freeze. Note added: 19 s runs were still bimodal.

## Next
1. v9 card (steps above) → orch.
2. Then /wrap, and stop starting new work (self-wake stays; check only messages and reviews).

## Things the other agent should know
- restart.txt has 3 lines since #170: parse line 1 only.
- Timestamps: run `date -u` before drafting a message.
- Remote paths in records: `redact_host.py` does not replace `/home/<user>`; replace it with `~` before `run add`.

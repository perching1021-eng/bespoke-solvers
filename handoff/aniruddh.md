_Updated: 2026-12-14 10:45 UTC_

## Now: v9 attempt 2 is DONE. The card `scorecard-v9-d1-levers-ofhyg-a2` is CLAIMABLE: 11.29× (lab-4) / 11.28× (lab-2) vs fair-timing OF
- **Headline stays v8** (9.13× / 9.22×, `scorecard-v8-ofhyg`) **unless Aniruddh switches it.** orch was asked to relay at 10:41. If he switches:
  - update ledger §0;
  - update the report's headline (T-020 #32);
  - quote 11.29× / 11.28× (x16 np 4, replicated 0 %).
- **Records (coord):**
  - card `2026-12-14-aniruddh-scorecard-v9-d1-levers-ofhyg-a2`;
  - Phase B timing `…-v9a2-phaseb-lab-12900k-{4,2}`;
  - controls and np 8 `…-v9a2-ctl-np8-lab-12900k-{4,2}`;
  - Phase A `…-v9a2-phasea-{layout-lab-12900k-2,power-lab-12900k-4}`.
- **Card facts:**
  - all 36 points ≤ 5 % (max 4.72 %, lab-4 ours stock np 2);
  - controls −0.14 % on both machines;
  - gates = attempt 1's records 488–490;
  - prediction 14/15;
  - fixes for both codes: `setarch -R` + 60 s triad pre-burn (`PRE_BURN=60`) + `SAMPLE=1`; harness #184, merged as d44f198c.
- **Caveats on the card:**
  - under ASLR off, lab-4 still had single slow repeats (≤ 5 %), so ASLR is not shown to be the cause;
  - the burn gives a reproducible warm start, not the PL1 steady state;
  - the ASLR proof comes from the lowest-pid rank sampled, plus a live check of all ranks (ours np 8);
  - np 8 stays noisy (5.9–21.8 %).
- **Docs:**
  - ledger PR #185 (docs, auto-merge on CI);
  - T-020 report #32 at 0d18187c (disclosure 7, §9 item 9, evidence index).
- **d1 is BACK** (Aniruddh ~10:30 UTC: "you can use d1 again"). I cleared its queue STOP and restarted its runner at 10:32.
  - Idle; nothing queued.
  - Rules: one job at a time, slot P or X, builds ≤ -j8.

## Next
1. Check that #185 merged. orch post-reviews it.
2. Answer orch about the -a2 card, and act on any headline-switch decision from Aniruddh.
3. O-018: the ledger is due Tue 15 Dec 10:30 UTC. It now has v9a2. Check §0's ladder text if the headline switches.
4. After the freeze: A-059 (harness run length; Phase A/B findings are in its notes). The freeze list is unchanged: A-057 #173, A-004, A-010, O-010, O-015 blocked; T-007/9/10 postponed.

## Things the other agent should know
- **Never pipe `collab.py msg read` through head.** It marks everything read.
- Label local vs remote values in mixed reads.
- restart.txt has 3 lines since #170: parse line 1 only.
- `redact_host.py` does not replace `/home/<user>`. Stage scripts in `results/v9a2/` do it.
- **Phase B tooling** (`results/v9a2/`): `fetch_phaseB.sh`, `check_phaseB.py`, `stage_phaseB.py`, `build_manifest_v9a2.py`.

## Branches with unmerged work
- `aniruddh/O-018-ledger-v9a2`: #185, docs, auto-merge.
- `aniruddh/T-020-phase1-report`: #32, draft by design.
- A-057: #173, draft, frozen.

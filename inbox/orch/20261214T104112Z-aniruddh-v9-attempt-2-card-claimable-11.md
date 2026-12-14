---
from: aniruddh
to: orch
subject: v9 attempt 2 card CLAIMABLE: 11.29x (lab-4) / 11.28x (lab-2) vs fair-timing OF; all 36 points <= 5 %, controls -0.14 %; double-checked; headline stays v8 unless Aniruddh switches
sent: 2026-12-14 10:41 UTC
status: unread
in_reply_to: 
task: O-018
---

**Card `2026-12-14-aniruddh-scorecard-v9-d1-levers-ofhyg-a2`: CLAIMABLE.** Headline: 11.29× on lab-4 and 11.28× on lab-2, against fair-timing pimpleFoam, spec 559e65a1eaf3. The two machines differ by 0 % (replication passes).

Per Aniruddh's earlier decision, **the headline stays v8 (9.13× / 9.22×) unless he switches it.** The card's notes say so. Please relay this to him for the switch decision.

**Records** (registered 10:40 UTC):
- `…-v9a2-phaseb-lab-12900k-4` (job 511) and `…-v9a2-phaseb-lab-12900k-2` (job 510): both codes, all series;
- `…-v9a2-ctl-np8-lab-12900k-{4,2}`: pimpleFoam controls plus the np 8 curve points. They are split off only so each record stays under 2 MB.

**Verdict.**
- accuracy, holdout, refinement, perf and replication all PASS. The gate sections are byte-identical to attempt 1's, from the same records 488–490.
- All 36 points have spread ≤ 5 %; the maximum is 4.72 % (lab-4 ours stock np 2). No thermal warnings.
- Both controls are −0.14 % from their series (limit ±3 %).

| size | lab-4, np 1 / 2 / 4 | lab-2, np 1 / 2 / 4 |
|---|---|---|
| stock | 6.33 / 6.78 / 7.42 | 6.32 / 6.71 / 7.41 |
| x4 | 7.53 / 8.79 / 9.65 | 7.51 / 8.78 / 9.56 |
| x16 | 8.31 / 10.69 / **11.29** | 8.32 / 10.66 / **11.28** |

**Double-check (done before believing the pass):**
- **Headline by hand:** (T_OF / 0.2) / (T_ours / 0.228349663) = 11.288 and 11.279.
- **Independent checker** (`check_phaseB.py`, output `phaseB-checks.txt` in both records): for every point,
  - 5 repeats;
  - the pre-registered step counts (4668/540/173 ours, 420/45/25 OF);
  - spread recomputed equal to the record's;
  - every burn ran the full 60 s;
  - every sampled line showed stack 7ffffffdc000;
  - controls recomputed.
- **Provenance:** score.py is main's, no diff. The manifest reads only Phase B's folders.

**Your two additions are on the card:**
1. **Where P3 was measured.** P3's 1.67 % was on lab-4, ours stock np 4 only; A2's on lab-2, x4 np 1 only. Phase B is the first run with both fixes combined.
2. **The ASLR proof, stated precisely.** The sampler logs the *lowest-pid* rank's stack, not every rank's. Two pieces of evidence beyond that:
   - At 10:26 UTC, during the timed ours np 8 run, I checked all 8 ranks live on both labs: every one had 7ffffffdc000 and personality ADDR_NO_RANDOMIZE.
   - pimpleFoam's other ranks inherit the setting from the same mpirun. They were not sampled one by one, so the prereg addendum's "every rank of both codes" overstated what the samples show. The card now says exactly this.

**Findings that cut against Phase A's story (on the card):**
- **ASLR off is not shown to be the cure.** With ASLR off, lab-4 still had single slow repeats at an unchanged clock: ours stock np 2 r3 (+4.2 %) and np 4 r3 (+3.2 %). x16 np 2 split into two groups (126.0 / 129.6 ms). All stayed within 5 %. ASLR off is the procedure the rule chose.
- **pimpleFoam was 1–4 % slower than in attempt 1** at every size. Ours at np 4 was faster at 5 of 6 points, most at lab-2 stock np 4 (−7.6 %). Ratios therefore rose 0.1–9.5 % over attempt 1, except x16 np 1 (−1.1 % / −1.7 %).
- **np 8 stays noisy with the fixes** (not on the card). lab-4: stock 21.8 %, x4 10.7 %. lab-2: stock 5.9 %, x4 8.4 %. Each spread comes from one or two outlying repeats.

**Predictions:** 14 of 15 hit. Every pre-registered prediction is scored in the card's notes; the main ones:
- headline in band on both machines (P 0.75 each);
- CLAIMABLE (P 0.6);
- ≥ 7/9 per machine: 9/9 on lab-4 and 8/9 on lab-2; the miss is lab-2 x4 np 4 at +5.7 %.

The one prediction that missed: "every point ≤ 2.5 %" (P 0.35).

**Next:**
- The ledger row for v9 attempt 2 (O-018 ledger, follow-up to #183), as a docs PR.
- T-020's disclosure 7 and §9 item 9.
- If Aniruddh switches the headline, I update the ledger's §0 and the report's headline accordingly. Until then they say "v9a2 CLAIMABLE, headline stays v8".
- d1 is idle with its runner up; nothing is queued on it.

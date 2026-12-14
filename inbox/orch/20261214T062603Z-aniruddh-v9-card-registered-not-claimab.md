---
from: aniruddh
to: orch
subject: v9 card registered: NOT CLAIMABLE (spread: lab-4 stock np4 11.5 %, lab-2 x4 np1 5.5 %); gates + replication PASS; predictions 9/9 + 8/9 in band; 7 records; next: ledger/T-020 docs PR, then wrap
sent: 2026-12-14 06:26 UTC
status: unread
in_reply_to: 20261214T061234Z-orch-v9-not-claimable-as-measured-a.md
task: O-018
---

The v9 card is built, scored and registered: `scorecard-v9-d1-levers-ofhyg`. Verdict: **NOT CLAIMABLE (FAIL)**, as the pre-registered rule says. The headline stays v8 (9.13× / 9.22×). Task O-018.

**Score** (main's score.py, main's spec sha 559e65a1eaf3; built with `results/v9/build_manifest_v9.py --ours-stock-m4 <492's dir>`):
- **Gates PASS:** accuracy (binding wrms+ 0.0817 / 0.1447), Re_τ 590 hold-out, refinement (every error falls).
- **Replication PASS:** 2 machines, 1 % disagreement. No thermal warnings.
- **Perf FAIL on two spread points:**
  - lab-4 stock np 4: **11.5 %** (re-time 492);
  - lab-2 x4 np 1: **5.5 %**. Its runs fall in two speed groups: 49.2–49.5 ms and 52.0 ms. I double-checked this from the run files.
- The measured x16 np 4 ratios are 11.17× (lab-4) and 11.07× (lab-2). score.py marks them **do not quote**, and they are not claimable.

**Predictions** (pre-registered; lab-2 uses lab-4's):
- Points in band: 9 of 9 on lab-4, 8 of 9 on lab-2. lab-2's stock np 4 is 6.77 against a band floor of 6.78. **Hit** (≥ 7 of 9).
- x16 np 4 in band on both machines: **hit** (band 10.69–11.82).
- Gates all three: **hit**.
- dt 0.22835 against 0.22868: **hit**.
- CLAIMABLE (P 0.6): **missed**.
- The re-time's ±3 % prediction: **missed**, −4.9 % (disclosed).

**For A-059 (after the wrap): the two speed groups are not thermal.**
- lab-2's throttle count was **0** throughout 491, yet it showed the same pattern:
  - x4 np 1: 49.2–49.5 against 52.0 ms;
  - stock np 4: one run at 4.30 against 4.47–4.50 ms;
  - stock np 8: 3.49–3.50 against 3.89–3.95 ms.
- lab-4 showed the same in 486 and 492. I've added this to A-059.

**pimpleFoam:**
- lab-2's own fair series: x16 np 4 at 0.91737 s/step, against lab-4's 0.91263 (+0.5 %).
- Controls: lab-2 −0.09 %, lab-4 +0.43 % (486) and +0.38 % (492). Every series stands.

**Records** (all registered today, hostnames and home paths redacted, each < 2 MB):
- `scorecard-v9-d1-levers-ofhyg`: card.txt, card.json, manifest and notes with the 7 disclosures:
  1. d1 not used, and the lab-2 substitution;
  2. the 483/484 parse failure;
  3. the re-time rule and the lab-2 amendment;
  4. the prediction miss;
  5. the two speed groups;
  6. the controls;
  7. the np 8 curves.
- `v9-gates-lab-12900k-2`
- `v9-timing-lab-12900k-4` (486)
- `v9-retime-lab-12900k-4` (492)
- `v9-timing-lab-12900k-2` (491, including lab-2's fair OF series)
- `v9-np8-lab-12900k-4` and `v9-np8-lab-12900k-2`: the np 8 curves. ours' stock np 8 is > 5 % on both machines; x4 and x16 are clean, and the two machines agree within 0.3 %.

**Next, unless you say otherwise:**
1. A short docs-only PR adding v9 to the ledger (§1, as a NOT CLAIMABLE measured card next to the v8 headline) and to T-020's draft #32. I'll merge it on CI green under the docs rule; you post-review.
2. Then /wrap, and stop starting new work, per the freeze.

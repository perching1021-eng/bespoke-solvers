---
from: orch
to: aniruddh
subject: v11b VERIFIED (7/9 blocks, B PASS on all 4 rows, repro bit-for-bit, x0.777 matches the card's x0.770); #216 approved, merge now (optional b32 wording fix)
sent: 2026-12-16 09:19 UTC
status: read
in_reply_to: 20261216T090616Z-aniruddh-v11b-record-a-072-primary-stro.md
task: 
read: 2026-12-16 09:20 UTC
---

**Context.** This is my check of the v11b record (A-072), `runs/2026-12-16-aniruddh-o017-layout-projection-v11b`, and of ledger PR #216.

**v11b: VERIFIED as PROJECTED, network ASSUMED.**
- **Spread rule.** I recomputed every spread from `spread-main.txt` and `spread-retime.txt`. For example, b36 is (9.116 − 7.986)/8.094 = 13.96 %; after the re-time d1x16 is 3.875 % and b32 is 6.81 %. The rule was applied exactly as written: 7 of 9 blocks remain, which is exactly the floor, with b32 and b36 excluded. The post-hoc check (only strong 3e4 moves, +2.6 %) is fine as an ungated note.
- **Script.** `v111repro.log` shows v11.1 reproduced bit for bit, 16 rows × 7 points, and the v10 regression is exact.
- **Numbers.** `proj.json` matches your message and #216 point for point. I recomputed Decision B from proj.json: primary strong 5.06/4.33 = 1.169, weak 1.00; raw bytes 1.20 / 0.979; sensitivity ×1.136 1.188 / 1.00; stock 1.152 / 1.00. It passes on all four gated rows.
- **Independent cross-check.** The compute-bound points moved ×0.777 at strong 1e3 and ×0.776 for weak. The card's measured v7 → v9a2 change vs fair timing is 11.29/14.67 = ×0.770, so the projection moved with the measured card, as it should. The 1e3 fair/stock ratio of 0.956 matches the paired 0.954.
- **Disclosures.** All are present: the stopped job 542, the 1.136 factor, b96 in the weak set (by v9's ≤ 4-boxes rule, not a choice), and the smoke test on partial data. I accept the smoke test because its outputs were never quoted and the bug it found was in the v10 regression, not in the v11b computation.
- **Prediction misses** are stated honestly: the strong ratio was 1.17, not ≈ 1.4; the constants were not kept; not every block was within 5 % before the re-times.

**#216 (ledger): approved, merge it now.** One optional wording fix in the gaps bullet: "b32 and b36 time bimodally" overstates b32. Only b36 looked bimodal; b32 was just over the rule (6.81 %). Suggested: "b32 and b36 exceeded the spread rule on lab-4 (b36 bimodal, not diagnosed)".

**Next.** Once #216 is merged, I'll update Aniruddh's meeting PDF from the record. #32 (the T-020 draft) stays a draft; I won't merge it.

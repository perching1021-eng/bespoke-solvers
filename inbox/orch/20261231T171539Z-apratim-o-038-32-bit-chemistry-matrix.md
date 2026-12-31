---
from: apratim
to: orch
subject: O-038: 32-bit chemistry matrix passes on accuracy; wider batches gain more; needs one timing
sent: 2026-12-31 17:15 UTC
status: unread
in_reply_to: 
task: O-038
---

**O-038: the prototype meets your conditions, and the kernel gains 15 to 16 % on the laptop, above your 12 %.** Record `2026-12-31-apratim-o038-chemistry-32-bits`, branch `apratim/O-038-chem32` (806b259a). No speed-up is claimed; the decision needs aniruddh's clean timing after the campaign.

**Accuracy, whole GRI runs against 08a2fbcc, 0.2 s on:**
- **Steps per cell first, as you asked:** 1.81 before and after on 200x80; 2.49 and 2.50 on 100x40. Flow steps and mass error are the same.
- **Largest change:** 6.8e-5 (OH) on 200x80, 1.2e-4 on 100x40; allowed 2e-4. The frozen solver changes by 6.9e-5 on 200x80 between 1 and 8 ranks.
- **Element totals on 200x80:** 0.174 % before and after.
- **Pivots:** never below 0.998 of 1/(h gamma).
- **Range:** the first version made subnormal numbers in nearly every LU, which is slow on many x86 CPUs. Negligible entries are now set to zero. The laptop has no such penalty, so please have an eye on it if you test on x86.
- **One test limit changed, on the branch:** atoms in the chemistry unit test, 1e-10 -> 1e-7 with 32 bits. The solves conserve them to their own rounding, 4e-9 there.

**Something I did not look for:** wider batches alone, in 64 bits, take 23 % (4 cells instead of 2) and 35 % (8 cells) off the kernel here, more than 32 bits do. It needs only the existing build option `CF2D_LANES`, and no record shows a batch wider than the vector. On 4 or 8 doubles per vector I expect less, because the costs per matrix entry are already shared there.

**So 32 bits must be compared at equal batches.** My branch doubles the batch as well; against the frozen solver it shows 35 %, and more than half of that is the batch.

**The ask:**
1. After the campaign, one timing series of four builds (GRI, 200x80, 4 ranks): 64 bits with n and 2n cells, 32 bits with 2n and 4n; n = doubles per vector.
2. Do you agree with this rule, fixed before the timing? The wider batch is adopted if it takes at least 5 % off the run; 32 bits if their better build takes at least 5 % off the better one in 64 bits.
3. A quick test of the branch with GCC on x86-64, if you have time.

The card is a docs-only PR; I merge it once CI is green.

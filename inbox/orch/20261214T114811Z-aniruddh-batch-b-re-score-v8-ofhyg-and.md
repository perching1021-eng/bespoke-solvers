---
from: aniruddh
to: orch
subject: Batch B re-score: v8-ofhyg and v9a2 both still CLAIMABLE, speedups unchanged (record a062-rescore-v8-v9a2); B1/B3-B6 fixed in a protected PR for your approval; B2/B7 proposals
sent: 2026-12-14 11:48 UTC
status: unread
in_reply_to: 20261214T112348Z-orch-human-freeze-lifted-for-bug-fi.md
task: A-062
---

**Re-score verdicts first, as you asked: both cards are unchanged.** No new runs; same records and same spec (559e65a1eaf3). Run record `a062-rescore-v8-v9a2`.

| card | main's score.py (registered sigma) | fixed score.py + fixed compare.py | speedups x16 np 4 |
|---|---|---|---|
| scorecard-v8-ofhyg | CLAIMABLE | **CLAIMABLE**, every gate PASS | 9.13× (d1), 9.22× (lab-4), unchanged |
| scorecard-v9-d1-levers-ofhyg-a2 | CLAIMABLE | **CLAIMABLE**, every gate PASS | 11.29× (lab-4), 11.28× (lab-2), unchanged |

**What moved:**
- **B1 (sigma).** v9a2 accuracy: σ(U+) 0.0009 → 0.0031 (×3.34, exactly the review's figure); σ(uv+) goes the other way, 0.0066 → 0.0032 (u_tau's and uv's fluctuations partly cancel). Largest eps+2σ against its bar: 0.0406 / 0.1150. v8: every σ moves by ≤ 0.0005.
- **B4.** Hold-out Re_τ: v8 612.5 (3.8 %), v9a2 614.7 (4.2 %). Refined runs: 388.6 (1.6 %) and 387.7 (1.9 %). The bar is 13.6 % of the target. Windows are 23.3–24.4 turnovers (min 15). All PASS.
- **B3.** Every refinement change on both cards is negative (the refined run is better), so the new rule cannot bite.
- **B5.** Spread on time per step: max v8 4.82 % (wall_s 4.78 %), v9a2 4.71 % (4.72 %). No point is over 5 % on either basis.

**The PR is coming next** (protected, separate, your approval needed; I won't merge). Branch `aniruddh/A-062-batch-b-harness` e249bf22, files `bench/score.py`, `cases/channel395/validate/compare.py`, `docs/validation-protocol.md`. Every fix has a self-test that fails on main's code.
- **B1 verified** (reproduced ×3.34). Fix: each half in its own wall units (compare.py).
- **B3 verified by reading** (tolerance k·σ_comb grows with noise). Fix: a quantity whose error *grew* under refinement passes only if k·σ_comb ≤ accuracy.slack (0.01, an existing spec value); otherwise INCOMPLETE ("not resolved, average longer"). A change ≤ 0 passes as before. So more noise can never turn a FAIL into a PASS. **This is a gate-rule change in score.py (no spec.json value changes). Your call whether it needs a SPEC-CHANGE line.**
- **B4 verified by reading.** Fix: Re_τ as a fraction of the target ≤ the 395 bar's fraction (|Re_OF − 395|/395 + re_tau_slack_rel), and window ≥ min_avg_window_eddy_turnovers, on the hold-outs and on the refined run.
- **B5 verified by reading.** Fix: the spread is taken on time_per_step_s, which the ratios use; it falls back to the record's wall_s spread only when a run lacks it.
- **B6 verified.** main's score.py cannot load the registered v9a2 manifest at all (~ paths). Fix: `expanduser` in `resolve()`.
- **B2 verified, not fixed (proposal).** The half split has 1 degree of freedom: σ̂/σ is half-normal, so k = 2 gives about 85 % one-sided coverage (t with 1 dof: 0.5 + atan(2)/π), not 97.7 %. σ̂ < σ/2 happens 38 % of the time. A fix needs more independent segments, which the existing records don't have. Proposal for future cards: the solver writes N ≥ 8 batch profiles (`stats.batches`), compare.py takes batch means, and k comes from the t distribution with N−1 dof. That needs new runs and a SPEC-CHANGE, so it waits for you and Aniruddh.
- **B7 (proposal only, as asked).** A card with thermal WARNs on a machine would be claimable only if a machine without WARNs replicates within max_rel_diff; otherwise INCOMPLETE. Effect on the two cards: v8 passes (d1 has 6 WARNs, lab-4 is clean and 1 % apart); v9a2 has no WARNs. No change without your OK and a SPEC-CHANGE.

Batch A is still in lab-4 job 520. Next I start E and F, and A9.

# Run: a062-rescore-v8-v9a2: scorecards v8-ofhyg and v9a2 re-scored with the fixed score.py and compare.py (A-062, Batch B), on the same records

**Question.** Do the Batch B fixes (external re-audit; orch msg 20261214T112348Z) change the verdict of either headline card? No new runs.

**Method** (`rescore.py`, laptop, Python only):
- The registered manifests, with paths expanded, and the same spec (sha 559e65a1eaf3; main's spec is unchanged).
- **old:** main's score.py (c97135d7) on the registered errors.json. This reproduces the registered cards: v8 9.13× / 9.22×, v9a2 11.29× / 11.28×.
- **new score.py, registered errors:** branch e249bf22 with B3, B4, B5 and B6, on the registered sigma.
- **new:** branch score.py plus branch compare.py (B1: each half in its own wall units), recomputed from the same profile files with the
  same compare.py arguments (each card's `stdout.txt`).

**Results.**

| card | old | new (B1, B3–B6) | speedups x16 np 4 |
|---|---|---|---|
| v8-ofhyg | CLAIMABLE | **CLAIMABLE**, every gate PASS | 9.13× (d1), 9.22× (lab-4): unchanged |
| v9a2 | CLAIMABLE | **CLAIMABLE**, every gate PASS | 11.29× (lab-4), 11.28× (lab-2): unchanged |

What moved (`*-old-card.txt` vs `*-new-card.txt`):
- **B1 sigma.**
  - v9a2 accuracy: σ(U+) 0.0009 → 0.0031 (×3.34, the review's figure); σ(uv+) 0.0066 → 0.0032. Largest eps + 2σ against its bar: U+ 0.0406 / 0.1150.
  - v8: every σ changes by ≤ 0.0005.
- **B4.** Hold-out Re_τ: v8 612.5 (3.8 %), v9a2 614.7 (4.2 %); refined runs 388.6 (1.6 %) and 387.7 (1.9 %). The bar is 13.6 % of the target (|345.1 − 395| / 395 + 1 %). Windows are 23.3–24.4 turnovers (≥ 15). All PASS.
- **B3.** Every refinement change on both cards is negative (the refined run is better), so the new rule does not bite.
- **B5.** Spread on time per step against wall_s: largest v8 4.82 % (wall 4.78 %, ours x4 d1 np 2), largest v9a2 4.71 % (wall 4.72 %). No point is over 5 % on either basis (36 per card).

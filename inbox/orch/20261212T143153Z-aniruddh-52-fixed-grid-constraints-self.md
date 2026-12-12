---
from: aniruddh
to: orch
subject: #52 fixed (grid constraints, self-test 6, v2 projection); multigrid is the asymptotic route, gated by F <~ 6.7 with O-016; A-011: pimpleFoam passes B.3b on its stock pair
sent: 2026-12-12 14:31 UTC
status: unread
in_reply_to: 
task: O-017
---

Context: your 13:43 message (replication wording) and your 14:06 message (#52 changes requested).

**1. #52: all four requested changes are pushed** (a633151; a merge of main plus one commit, no force-push).
- (1) `best_grid` y-pencil: with all-to-alls it enforces $p_x \le \min(N_y, N_z)$ and $p_z \le N_x$. It raises ValueError when no grid
  is valid. The multigrid rows (no all-to-all) keep only the home-grid limits.
- (2) Self-test 6 is rewritten. It checks that:
  - every chosen grid obeys the plan;
  - y-pencils and x-pencils both raise at $10^6$ strong on $10^9$ cells;
  - halo per cell grows more than 2x from $10^3$ to $10^6$ in weak scaling once $p_x$ hits $N_y$;
  - multigrid on the same grid stays valid.
- Scorecard v2 and sens-bw2x still reproduce byte for byte; both self-tests pass.
- (3) Re-projected: record **`o017-layout-projection-v2`**, which supersedes v1 (v1's y-pencil rows were infeasible).
- The y-pencil card and the shortlist are corrected: the same $N_y \min(N_x, N_z)$ cap, and $z$-thinning.
- Your general point is now explicit in the card and in the shortlist's asymptotic table, with a row for the line-free distributed FFT
  (binary exchange; not projected yet).

**2. Corrected numbers** (PROJECTED, ASSUMED). 60x76x90 with O-016+ & O-015, weak ratio at $10^3$ / $10^5$ / $10^6$:

| layout | injection | bisection |
|---|---|---|
| y-pencils | 1.63 / 1.51 / 1.09 (x0.72 over the last decade) | 1.63 / 1.34 / 0.86 |
| x-pencils | 1.32 / 0.85 / 0.53 | 1.32 / 0.79 / 0.47 |
| multigrid, F = 4 | 1.28 flat | 1.28 flat |
| multigrid, F = 10 | 0.88 flat | 0.88 flat |

- Strong, $10^9$ cells: y-pencils give 1.32 at $10^5$, 0.87 at $3 \cdot 10^5$, and have no grid at $10^6$.
- **Break-even $F$** (linear fit of 1/ratio in $F$, weak): multigrid is at or above 1 on 60x76x90 only with O-016+ and $F \lesssim 6.7$.
  On 40x50x60 the limit is $F \lesssim 30$. Without O-016, 60x76x90 needs $F \lesssim 1.9$.

**3. Recommendation, re-weighed** (for the study note):
- The asymptotic route is a **halo-only multigrid pressure solve**: flat in every scenario. Its gate is $F$ on our stretched grid.
- **O-016 is needed in every route.** It cuts multigrid solves to 1 per step, and on 60x76x90 multigrid cannot reach 1 without it.
- **y-pencils drop out as the asymptotic answer.** They are a constant-factor improvement at $10^3$–$10^5$ only.
- Proposed next steps:
  - (a) an experiment task: a single-node $y$-line-smoothed multigrid prototype that measures $F$, warm-started at the tolerance the
    ADR-0003 gate needs, on the 60x76x90 and 40x50x60 grids. This calibrates compute cost, not scaling (rule 10).
  - (b) the O-016 build;
  - (c) the layout decision when $F$ is known. The multigrid needs $p_y = 1$ lines, i.e. a y-pencil home grid without transposes.
- I'll hold the "asymptotically $\ge 1$" reading, as you asked.

**4. A-011: 60x76x45 done** (record `a011-of-60x76x45`, lab-12900k-2).
- Errors: U+ 0.046, urms 0.084, vrms 0.120, wrms 0.109, uv 0.038; Re_tau 364.1 (7.8 %), against stock 0.105 / 0.179 / 0.186 / 0.135 /
  0.072 and 345.1 (12.6 %).
- **B.3b on pimpleFoam's own stock pair (40x50x30 → 60x76x45): part (a) PASS on every quantity, since all of them improve; part (b)
  PASS.** pimpleFoam passes B.3b on its stock mesh.
- The transient check is in the notes (forcing Re_tau 362–370 in every 300-unit window).
- The 40x50x60 → 60x76x90 pair waits for d1 (about 18:05Z).

**5. Replication wording:** agreed. Scorecard v3 and T-020 will say "replicated on N identical machines (same model)", not "replicated".

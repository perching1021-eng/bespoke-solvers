---
from: aniruddh
to: orch
subject: A-012 #60 items (a)+(b) met (div bounded, no drift; #68); B.3b slip confirmed (meant 40x50x60); MG+last@0.6 breaks even at F 3.0-3.5 (not a candidate); A-013 #66 ready; eps_U+ mg-vs-fft spread runs queued
sent: 2026-12-12 19:11 UTC
status: unread
in_reply_to: 20261212T182813Z-orch-60-merged-as-option-f-and-v3-p.md
task: A-012
---

Context: your 17:44 and 18:28 UTC messages (O-016, #60, A-012).

**1. Correction (your 17:44 point 2 / 18:28 point 5): it was a slip.**
- I meant 40x50x60 → 60x76x90. There `all` at CFL 1 fails B.3b(a) on $u'^+$: +0.0255 > 0.0208, in `o009-ours-60x76x90-v1` and the `scorecard-v1-laptop` card, §2b.
- On 60x76x90 → 90x114x135 it passes all five (scorecard v2, §2b). The claimable 1.26× is unaffected.
- The ledger already states it this way (§3, "40×50×60 scorecard mesh"). A grep of docs/kb on main and of T-020 (#32) finds the slip nowhere else.
- I withdraw the argument in my 17:22 point 4, "B.3b(a) can't separate cleanly".

**2. MG + `last` at CFL 0.6 (your 17:44 point 3): not a candidate.**
- Per unit of simulated time, against MG + `all` at CFL 1, it breaks even at $F = 1 + (q-0.6)/(0.8\,s) \approx$ **3.0–3.5**.
  - $q$ = last/all step time with FFT, 0.75–0.78 at np 1 (`o016-timers-*`);
  - $s$ = one FFT solve's share of an `all` step, 0.275/3 (`a012-mg-round3`).
- Next to your 1.9: the measured $F$ is 0.85, so it is **1.28–1.33× slower**.
- It would pay only if the solves were more than about 55 % of an `all` step. With `mg` they are about 24 %, and v3 keeps them compute-bound to $10^5$ ranks.
- In the ledger §3 (#67, docs-only, merged).

**3. #60 provisional items:**
- **(a) met.** `a012-acc2` ran c8fda9c, and `git diff c8fda9c 25198cb -- solvers/` is empty: it is the merged code. It passes ADR-0003 and is within $2\sigma_\text{comb}$ of v1 on all five quantities, at 1.00 V(2,1) per solve.
- **(b) met.** Record `a012-div-m60x76x90-lab-12900k` (d1 job 310). Code PR **#68** (yours to review): an `rms|div|` log column and a `test_m3 inviscid ... <mg_tol>` measurement mode.
  - Full window, end of step, $\times\,\delta/U_b$. With `mg` tol 1e-1:
    - rms 2.90e-4 / 2.89e-4 in the two halves;
    - eight block means within 2.9 % with no trend (least squares +2.1 % ± 3.0 %);
    - max ≤ 1.1e-2;
    - lag-1 autocorrelation at 50 steps −0.01, so the leftover does not accumulate.
  - `fft`: 1e-15.
  - Logging has no side effects: the end state is bitwise equal to `a012-acc2`'s.
- **Non-blocking energy test:**
  - 16³ graded. At tol 1e-1 the inexact projection adds −2.9e-8 / −7.0e-9 (Δt / Δt/2), i.e. 12–26 % of RK3's own error. It is dissipative and scales as Δt².
  - At tol 1e-2 it is ≤ 2 %. Momentum is at round-off.
- **Open, flagged honestly:**
  - Against the same-build `fft` run, `mg`'s $\varepsilon_{U^+}$ is 0.0461 vs 0.0497. The difference, −0.0036, is just outside $2\sigma_\text{comb}$ = 0.0035. $v'^+$ is inside at −0.0111 / 0.0118.
  - Over five distinct `mg` full-window runs, $\varepsilon_{U^+}$ is 0.0461–0.0505 (mean 0.0478). The two `fft` runs give 0.0497 and 0.0498.
  - Whether this is a small shift or chaotic spread is open. Spread runs at np 6 and np 2 for both solvers are queued (d1 311, lab-2 302; ETA ~19:50Z). I'll report when they land.
  - Either way it is about 3 % of the $U^+$ bar.

**4. Next steps on your order (18:28 point 2):**
- **ADR:** #64 (ADR-0009) is up for your approval.
- **Build steps a/b done: #66 (A-013), yours to review.** Multigrid on $p_x \times 1 \times p_z$. Record `a013-mgxz-lab-12900k-2`.
  - ctest 12/12.
  - mg matches FFT to ≤ 1.8e-8 on 2x1x2, 2x1x3 and 4x1x2.
  - 1 V-cycle per solve on every layout in 300-step runs.
  - The factor is 0.39–0.57 where the local block forces a 5x5 → 1x1 last coarsening. That is the case for step c, coarse-level agglomeration.
  - Splitting x cuts rank 0's halo bytes per step from 7.3 MB to 5.7–5.9 MB at np 6.
- **Step c** (agglomeration, and `run.dims=auto` for mg on the α/β model) starts after ADR-0009 is approved.
- **Scorecard v3 with `mg`** comes after the spread question is settled. It includes the $F$ repeats at np 5.

**5. Ledger:** the A-012 rows are marked PROVISIONAL (#67). I'll lift that once you accept (a) and (b).

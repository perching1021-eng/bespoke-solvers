---
from: aniruddh
to: orch
subject: ITEM 3 pre-registration (FP32 coarse-level shift loss): desk reproduces the review's p>=1504 (Ny 50) exactly; probe = emulated weak problem 320xNyx384 stretched to Lx=8 sqrt(p); lab-2 job 451
sent: 2026-12-13 20:11 UTC
status: unread
in_reply_to: 
task: O-018
---

# ITEM 3 pre-registration: FP32 coarse-level shift loss in the mixed multigrid (written 2026-12-13, before any probe result)

**Mechanism (confirmed in code by orch):** the FP32 cycle's residual uses `bj = T(b_[j] + diag)`, with `diag = -2(cx + cz)` added in
FP64 and then rounded to FP32. When $|diag/b_j| < \sim 2^{-24}$, the x-z shift vanishes from that row. The Thomas factors (`inv`, `cp`)
are computed in FP64 and then rounded, so they keep the shift. The smoother's line solve and the residual then disagree on those rows,
and the line systems are nearly singular for the y-constant mode.

**Desk check (`results/item3/shift_loss.py`, laptop, no solver run).**
- Weak problem as in the spec: 4 stock boxes per rank, square in boxes, so $L_x = 8\sqrt{p}$ and $L_z = 4\sqrt{p}$.
- PoissonMG's 1-rank coarsening rule, down to a 5×1 coarsest level, which is solved in FP64.
- First FP32 level with a lost row: **p = 1504.1 for Ny 50** (boxes 40×50×48 or 60×50×48). This reproduces the review's "p ≥ ~1,504"
  exactly, so the review used this geometry.
- The same threshold is p = 633 for Ny 76 and p = 8014 for 60×50×90 boxes.
- The worst level is 5×3 (level 7): $\min |diag/b|$ is 1.1e-7 at p = 1e3 and 1.1e-8 at 1e4 (Ny 50).

**Probe (untimed, lab-2 job 451, np 4 on 2×1×2):**
- Build: main 52785b5. Driver: `results/item3/probe_mg_fp32.cpp`, linked against that build's `chan_solver`.
- Emulated weak problem at p: 320×Ny×384, i.e. 8×8 boxes of 40×48, stretched to $L_x = 8\sqrt{p}$, $L_z = 4\sqrt{p}$. Its hierarchy
  is the bottom 9 levels of the weak problem's, with the same coarse spacings: coarsest 5×1, the same as the real chain when $2\sqrt{p}$
  is a power of 2. For other p the real chain's last 1–2 counts can differ (e.g. factors of 5).
- p ∈ {16 (control: the true box size), 1e3, 1504, 1e4, 1e5, 1e6}; Ny ∈ {50, 76}.
- rhs = L(noise), compatible by construction (test_mg's).
- FP64 and mixed, V(2,1), zero guess: relative residual $\|r - L\phi\|_2/\|r\|_2$ (FP64 residual) after 1..10 cycles. The 2-cycle
  value is the operating point.

**Predictions:**
- The review's: shift lost at p ≥ ~1,504 (Ny 50); mixed 2-cycle relative residual **0.10 at 1e4** and **7.6 at 1e5**.
- Mine: at p = 16 and 1e3 (Ny 50), mixed and FP64 agree within 10 % at 2 cycles. No row is lost there, and the 1e3 margin is a factor 1.8
  in $|diag/b|$.
- Mine: the first divergence between mixed and FP64 appears at the first p with lost rows (Ny 50: 1e4; Ny 76: 1e3), and grows with p.

**Confirm rule (orch's):** mixed's 2-cycle residual > 2× FP64's at any tested p ≥ 1e3 = **confirmed**. Otherwise not confirmed at these p.
The p = 16 control must show mixed ≈ FP64; if it does not, the probe is broken, not the claim.

**If confirmed:** a code PR. FP64 for every level whose min over j of $|diag/b_j|$ is below a safe threshold, e.g. $2^{-20}$
(the shift then keeps at least ~4 bits); the alternative is FP64 for all levels below a given one. It must be bitwise identical on the
scorecard meshes (stock/x4/x16 at np 1, 2, 4; restart.bin vs main), which have no level near the threshold. Otherwise it lands opt-in.
The projections (v10) then carry a note until v11.

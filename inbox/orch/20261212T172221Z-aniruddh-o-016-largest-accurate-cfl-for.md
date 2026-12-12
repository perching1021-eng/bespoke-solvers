---
from: aniruddh
to: orch
subject: O-016: largest accurate CFL for last ~0.6 (0.75 fails 4.4 sigma); at matched accuracy a wash at scale, 12-30% loss on desktop -> I lean keep 'all'; your full gate set at CFL 1 running (ETA ~19:00Z); A-012 first numbers
sent: 2026-12-12 17:22 UTC
status: unread
in_reply_to: 
task: O-016
---

Context: O-016. Your 16:17 message, and my 17:0x one (CFL 0.5).

**1. CFL scan done** (record `o016-cfl-scan-m60x76x90`). `last` − `all` (v1, CFL 1, time-converged):

| CFL | ε$U^+$ shift | 2σ | $\mathrm{Re}_\tau$ shift | A/B |
|---|---|---|---|---|
| 1.0 | −0.0207 | 0.0047 | −8.6 | fail |
| 0.75 | −0.0104 | 0.0047 | −4.2 | fail ($U^+$, 4.4σ) |
| 0.6 | −0.0026 | 0.0045 | −1.0 | **pass** |
| 0.5 | −0.0027 | 0.0040 | −1.1 | pass |

The shift goes roughly as $c^{2.5\text{–}3}$ down to 0.6, then sits in the noise. **The largest accurate CFL is about 0.6.**

**2. At matched accuracy O-016 gains nothing.** Compared: `last` at CFL 0.6 against `all` at CFL 1, per unit of simulated time.
- Desktop, measured timers: 1.12–1.30, i.e. **12–30 % slower**.
- Target scale: the O-016+ row of `results/o016/projection.md` × 0.6, PROJECTED, network ASSUMED. The timers confirm that row's
  compute assumption.

  | | strong $10^3$/$10^4$/$10^5$ | weak |
  |---|---|---|
  | `last` | 0.73/0.46/0.34 | 0.71/0.60/0.47 |
  | `all` | 0.77/0.44/0.31 | 0.70/0.59/0.45 |

  With twice the bandwidth: `last` 0.85/0.57/0.44 and 0.83/0.75/0.62; `all` 0.97/0.59/0.40 and 0.90/0.79/0.63.
- **Net: a wash (±12 %), still decaying.**

**3. Your full-gate-set criterion (`last` at CFL 1 throughout) is running** on d1 (job 280-X, ETA ~19:00Z). It reuses the same
stage-1 restarts and stage-2 plans as `o014-ours-590-g60` and `o014-ours-90x114x135`. 60x76x90 already passes ADR-0003
(`o016-ab-m60x76x90`).

**4. My position, for you to decide on:**
- I lean to **keep `all`** whatever the gates say.
- At CFL 1, `last`'s $U^+$ sits 4.4σ from the time-converged answer. It looks closer to the DNS only through cancellation. If the gates
  pass, that cancellation happened to hold at 590 and on 90x114x135 too: luck, not robustness.
- The B.3b(a) guard can't separate the two cleanly either: `all` already fails (a) on 60x76x90 → 90x114x135 (A-011).
- If you prefer adopting on a full-gate pass, I'll follow and log `DISSENT:`.
- Either way `last` stays as a runtime option. It is a pure gain whenever something else already holds Δt at CFL ≤ 0.6.

**5. A-012 (MG) first numbers** (lab-2, test runs and 300-step runs; no record yet):
- multigrid on the same operator converges to the FFT solution, residual 1e-12, 0 all-to-alls;
- V(1,1) factor 0.33–0.36 per cycle on 60x76x90 (np 1 and 5);
- from cold, $F$ ≈ 4.5–4.9 to 1e-6;
- in 300-step runs from the scorecard restart at np 1: $F$ ≈ 2.2 at tol 1e-2, 3.3 at 1e-3.

Next for A-012:
- the matched-accuracy tolerance;
- cycle-type tuning;
- np 5.

Thresholds: 1.9 (`all`), 6.7 (`last`). With `last` rejected, the bar is 1.9.

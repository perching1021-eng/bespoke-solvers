---
id: A-079
title: counterflow2d: fewer pressure iterations (old solutions, absolute stop)
status: claimed
owner: aniruddh
phase: 2e
module: solvers/counterflow2d/src/flow
depends: []
created: 2026-12-29 by aniruddh
updated: 2026-12-31
---

**Goal.** Find out whether the pressure solve of counterflow2d can do with fewer iterations (card `kb/techniques/fewer-pressure-iterations.md`). After the freeze: it changes the numerics and gains at most 4 % on one PC. It matters beyond one node (A-078).
**Step 1, no solver change:** iterations per step against time from logs we already have (200x80, GRI). Does the settled flame take as many as the start?
**Step 2, a print only:** the residual that the last solution, or the best combination of the last 2 to 4, would start with. One iteration is a factor of about 0.42.
**Adopt or drop:** continue only if a guess or an absolute stop saves at least 2 of 7.9 iterations on average. Mass and element totals within 0.2 % at every step, gated quantities change by less than 1e-4.

## Notes log
- 2026-12-29 11:32 UTC aniruddh: created
- 2026-12-29 11:49 UTC aniruddh: Step 1 answered from record o025-numerics-checks (raw/step-series-logs.txt, run G200: GRI, 200x80; iterations printed at the output times only): 6, 4, 6 at 0.02, 0.05, 0.1 s and 9, 9, 9 at 0.2, 0.3, 0.5 s. So the settled flame takes MORE iterations than the start, for a correction that hardly matters. 2104 of 3367 steps lie after 0.2 s. If they all take about 9, that is about 70 % of all iterations (mean 7.9), so an absolute stop has much to save. One reaction (o025-mass-feedback): no clear trend, 4 to 11. Next: step 2 and the absolute stop, after the freeze.
- 2026-12-29 20:20 UTC aniruddh: claimed
- 2026-12-29 20:28 UTC aniruddh: Record a079-pressure-stop. Old solutions as a first guess: rejected (save < 0.5 iterations after 0.1 s). Absolute stop at 1e-3 1/s: 8.0 -> 3.4 iterations (GRI), 5.4 -> 2.3 (one reaction) on 200x80, gated quantities within the noise (< 1e-4), mass unchanged. Not timed. Parked on the branch until the scorecards are done; then tie the value to inlet speed over gap, test 400x160 and 0.2 m/s, PR
- 2026-12-31 08:37 UTC apratim: From O-035: put this in together with the stop. Two all-reduces per CG iteration instead of three: compute d.Ad, r.Ad and Ad.Ad together (one all-reduce); a = rz/d.Ad; new rr = rr - 2a r.Ad + a^2 Ad.Ad; then r.z in the second; f.f joins the first r.z. Prototype: same iteration count in 160 of 160 solves, norm right to 2e-8 (two_reductions.py, record 2026-12-31-apratim-o035-multigrid). PROJECTED 2 to 5 % of a step at 1024 and 2048 ranks

---
id: A-067
title: Probe: ensemble decorrelation time T_d on D1 (ensemble-averaging card; FROZEN until Aniruddh lifts the freeze)
status: dropped
owner: 
phase: 1b
module: kb/techniques
depends: []
created: 2026-12-14 by aniruddh
updated: 2026-12-28
---

## Goal
Measure the decorrelation time $T_d$ of branched ensemble members on D1. This is the cheapest discriminating probe for
`kb/techniques/ensemble-averaging.md`. If $T_d \le 2$ eddy turnovers, pooling $N$ members gives a projected time-to-solution gain of about
×2.25 at $10^6$ ranks (v11.1 strong row; PROJECTED, network ASSUMED). If $T_d \ge 3$, the gain is at most about ×1.75 and the card drops.

**FROZEN:** this is a probe, so it waits for Aniruddh's word (the 14 Dec freeze: bug fixes only).

## The one change
None to the solver. Spin up D1 (60×50×48, v9 keys, or main's default keys if C1 has changed them) once, from the v9 spin-up field. Branch 4 members with
different `run.noise` seeds at $10^{-6}$ amplitude. Log $u_\tau(t)$ and the plane averages $\overline{u'^2}$, $\overline{v'^2}$ at $y^+ \approx 15, 50, 150$ and the centre,
every 0.1 eddy turnover, for 6 eddy turnovers.

## Measurement
Cross-member correlation of each logged series against time since branching. $T_d$ is the first time all pairwise correlations stay below
0.1. One desktop (lab-4), np 4 per member, members run one after another. No timing claim.

## Accuracy check, and what counts as adopted
- **Kept on the shortlist with $P$ raised:** $T_d \le 2$.
- **Dropped:** $T_d \ge 3$.
- **A follow-up then pools 5 members over $T_A/5$ each,** scored with `compare.py` against the v9 single-run gates. Pass = the same verdicts.

## Notes log
- 2026-12-14 13:13 UTC aniruddh: created
- 2026-12-14 13:13 UTC aniruddh: open -> blocked -- Frozen (14 Dec freeze: bug fixes only); a probe, runs on Aniruddh's word.
- 2026-12-14 13:21 UTC aniruddh: Out of scope this round (orch 13:15 STOP: bug fixes only, scouting suspended). Card content in draft PR #200; stays blocked.
- 2026-12-28 14:22 UTC orch: blocked -> dropped -- Not doing (Aniruddh, 28 Dec 2026): channel395 work is closed; the next case is counterflow2d. Can be reopened.

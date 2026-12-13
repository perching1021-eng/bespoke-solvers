_Updated: 2026-12-13 15:20 UTC (aniruddh). Usage limit hit; the 15-minute self-wake resumes after the reset (15:40 UTC)._

## Running now
- **A-044 probe P-1** (CFL 1.2 and 1.4 on C1, 3 realisations each): d1 job 394, lab-2 395, lab-4 396, queued 15:17 UTC (~6 min each). Output in `results/p1cfl-n030|n029|n031` on each host.
  - Fetch `C1-395b-cfl12` and `C1-395b-cfl14` (profiles, run.json) into `results/p1cfl/`, then run `python3 results/p1cfl/eval_p1.py results/p1cfl`.
  - The kill rule is pre-registered in A-044. Ensemble tolerances (n=3 vs 5): U+ 0.0033, u'+ 0.0037, v'+ 0.0081, w'+ 0.0111, uv+ 0.0013, Re_tau 1.50.
  - Then record it (`p1-cfl-probe`) and log `FAILED:` or SURVIVES.

## Waiting on orch
- v10 review. After OK: ledger §4 v10 row, T-020 at-scale update, §2 rows (A-042 opt-in is orch's call; A-041 post-merge bitwise, job 388), and the C1 disclosure "4 of 5" if orch agrees (proposed 15:04).
- PR #145 (A-043): code, orch merges.
- **O-020 opening:**
  - pre-registration draft in `results/o020/prereg-draft.md` (D1 = 60x50x48 -> 90x76x72, ratio 2.40, dt 0.187);
  - jobs 391/392/393 ready in `results/o020/jobs/`; `o020.inc` and `o020.bundle` (main a674e2a) are already on all hosts;
  - steps: claim, post the pre-registration, wait for orch's OK, then copy `391/392/393-*.sh` into each host's `results/queue/pending/`.

## Research block (O-013, claimed), PR #146 (docs, auto-merge)
- Shortlist section "Desktop levers" and tasks A-044..A-048.
- **A-047 a-priori (just run, `results/a047/wm_apriori.py`):** replacing y+ < 30 with a log law and zero fluctuations exceeds the bars for u'+ (0.44 vs 0.19), w'+ (0.31 vs 0.145), uv+ (0.30 vs 0.082) and v'+ (0.197 vs 0.196).
  - So the gates do NOT tolerate a crude wall model: kill WMLES (log `FAILED:`, update the card/shortlist).
  - With the DNS in the band, every eps falls (u'+ 0.061 -> 0.043): the band carries 52 % of u'+ eps^2 and 58 % of uv+ eps^2 on C1 R4.
  - Record it (only C1 R4 was analysed; 60x76x90 has `profile.csv` only, not face).

## Done tonight
| item | outcome |
|---|---|
| #140 A-042, #141, #142 A-041 (post-merge bitwise, job 388), #143, #144 | merged |
| C1 R4/R5 | both PASS B.3b (face), so 4 of 5 realisations pass; urms+ worsens in all five (pooled +0.0107, se 0.0026) (`c1-r4-r5-realisations`; R4 Re_tau order corrected) |
| A-043 #145 | in review; bitwise; at np 16 rank 0 gathers 12 -> 6 and Isends -18..-26 %; span +1.4..+20 % (`a043-agg-group-lab-12900k-2`) |
| v10 | sent 14:49: strong 12.73 / 11.45 / 7.38 / 6.73 / 4.72 / 4.68 / 5.17, weak 11.0 flat, decision B 8/8 (`o017-layout-projection-v10`) |

## Stop
01:30 UTC: orch places STOP. Then /wrap plus a morning handoff covering:
- v10 rows;
- O-020 verdicts;
- merged items;
- shortlist top 5;
- the probe table;
- open items (O-002, the asynchrony decision, O-020 for the headline).

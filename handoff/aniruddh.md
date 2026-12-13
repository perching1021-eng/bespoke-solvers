_Updated: 2026-12-13 18:27 UTC (aniruddh)_

## Now (overnight; STOP 01:30 UTC, orch places `.collab/coord/STOP`)
### 1. Scorecard v8 CANDIDATE = D1 (60x50x48) + momentum.reciprocal: DONE, sent to orch 18:19 for verification
- **`scorecard-v8-candidate-d1-recip`: CLAIMABLE 9.58× (d1) / 9.66× (lab-4)** at x16 np 4 on DRAFT spec #152 (sha c5c499156873). NOT the headline: v7 stays until Aniruddh chooses.
- Records: the card, `v8d1-timing-lab-12900k(-4)` (424/425), `v8d1-retime-lab-12900k(-4)` (431/432, the ONE stock re-time OK'd by orch 17:58; it passed).
- Gates (noise 0.34): B.1/B.3b/590 PASS; u'+ refinement change −0.0189 (no cancellation). Headline point below its pre-registered band (a miss, disclosed with the momentum shares).
- Local working files: `results/v8d1/` (notes.md, tables.md, build_manifest_v8d1.py, fetch_*.sh, jobs/); card build in `results/eval/scorecard-v8-candidate-D1-recip/`.
- **Pending:** orch's verification. Then the ledger (O-018) and T-020 get it ONLY as "candidate (pending Aniruddh)" in a docs PR.
- #152 (spec draft) is NEVER merged by an agent. #151 (A-049) merged 17:36 (2f7d2f5). #153 (kb) merged.

### 2. After the card (orch 18:21: labs free for parked probes, untimed or one machine at a time)
- **A-049 accuracy n = 3: SURVIVES** (record `a049-division-free-momentum` re-registered). Task A-049 is in review: orch merged #151, so orch can set it done.
- **A-050:** ctest 12/12 (419). Timing record `a050-division-free-projection` (step −4.4 % over A-049). Accuracy runs 433 (d1, noise 0.30, after 420), 434 (lab-2, 0.29), 435 (lab-4, 0.31), both keys, queued 18:26.
  Eval: fetch `results/a050-nXXX/C1-395b-both` → `results/a050/fetch/a050-nXXX/`, then `python3 results/a049/eval_a049.py results/a050/fetch a050 both`.
  PR branch `aniruddh/A-050-projection-reciprocal` (main + 185e83b + 19090ea cherry-picked; tree == 19090ea) is PUSHED. Open the PR (orch reviews) only if accuracy SURVIVES.
- **A-048:** discriminator 420 on d1: amd-cfl1 reproduced the NaN (step 4000, t 855); cfl05 and the WALE control next.
- kb: update division-free-stencils (A-049 accuracy 3/3, A-050 measured) in a docs PR after A-050's accuracy.

## Morning handoff draft: `results/morning/draft.md` (§2b has the v8 result; fill at 01:30 STOP)

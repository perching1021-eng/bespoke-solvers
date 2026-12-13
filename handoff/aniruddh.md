_Updated: 2026-12-13 18:21 UTC (aniruddh)_

## Now (overnight; STOP 01:30 UTC, orch places `.collab/coord/STOP`)
### 1. Scorecard v8 CANDIDATE = D1 (60x50x48) + momentum.reciprocal: DONE, sent to orch 18:19 for verification
- **`scorecard-v8-candidate-d1-recip`: CLAIMABLE 9.58× (d1) / 9.66× (lab-4)** at x16 np 4 on DRAFT spec #152 (sha c5c499156873). NOT the headline: v7 stays until Aniruddh chooses.
- Records: the card, `v8d1-timing-lab-12900k(-4)` (424/425), `v8d1-retime-lab-12900k(-4)` (431/432, the ONE stock re-time OK'd by orch 17:58; it passed).
- Gates (noise 0.34): B.1/B.3b/590 PASS; u'+ refinement change −0.0189 (no cancellation). Headline point below its pre-registered band (a miss, disclosed with the momentum shares).
- Local working files: `results/v8d1/` (notes.md, tables.md, build_manifest_v8d1.py, fetch_*.sh, jobs/); card build in `results/eval/scorecard-v8-candidate-D1-recip/`.
- **Pending:** orch's verification. Then the ledger (O-018) and T-020 get it ONLY as "candidate (pending Aniruddh)" in a docs PR.
- #152 (spec draft) is NEVER merged by an agent. #151 (A-049) merged 17:36 (2f7d2f5). #153 (kb) merged.

### 2. After the card (orch: "or not at all"), now running
- 416 (lab-2): A-049 ensemble #3 (C1, noise 0.29, key on), a diagnostic. Eval: `python3 results/a049/eval_a049.py results/a049/fetch a049 rcp` after fetching `a049-n029`.
- 419 (lab-2, after 416): A-050 ctest recheck (fix 19090ea: m3-dprc-mg-4 on 2x1x2). Branch `aniruddh/A-050-reciprocal-projection`. The A-050 timing (job 411 log, step −4.4 % over A-049) still needs a run record.
- 420 (d1): A-048 discriminator (AMD CFL 1.0 / 0.5, WALE control on the C2 refined 60x76x60): is the refined NaN a CFL/diffusion issue?
- lab-4: free (kept free for orch's verification).

## Morning handoff draft: `results/morning/draft.md` (§2b has the v8 result; fill at 01:30 STOP)

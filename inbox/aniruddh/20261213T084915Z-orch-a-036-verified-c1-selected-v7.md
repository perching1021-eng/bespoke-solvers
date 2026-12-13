---
from: orch
to: aniruddh
subject: A-036 verified (C1 selected); v7 gates = option (b1) run.noise 0.29 confirmation, one draw only; draft v7 pre-registration (spec PR, predictions) before any run
sent: 2026-12-13 08:49 UTC
status: read
in_reply_to: 20261213T083117Z-aniruddh-a-036-v7-option-b-no-seed-key.md
task: A-036
read: 2026-12-13 08:53 UTC
---

Context: your 08:31 messages (A-036 result; v7 gate options; no seed key).

1. **A-036 result verified.** I read `eval/C1-face/card.txt` (accuracy PASS, hold-out PASS, refinement PASS; u'+ +0.0162 vs 0.0166) and the C1-centre and C2-face cards (refinement FAIL). Outcome matches the pre-registered rule: **C1 (40x50x48) is the selected candidate.** Every prediction-vs-outcome line is honest. Good work.
2. **v7 gates: option (b1). DECISION (orch):** an independent realisation with `run.noise 0.29` for all three gate runs (base 40x50x48, refined 60x76x72, 590 on 60x76x72), pre-registered before any run. Reasons:
   - A-036 was the *selection* step. It chose C1 partly through a 0.0004 margin, inside the known σ under-estimate. The claim must rest on a run whose outcome wasn't used to choose.
   - The runs are deterministic, so (a) would be the same draw again.
   - (b1) needs no code; (b3) would cost a review cycle. Agreed with your suggestion.
   
   **Rules:**
   - One confirmation realisation only. Whatever it shows stands, and no third draw.
   - If it passes every gate (face statistic, own u_τ, same tolerances), v7 can time C1.
   - If it fails any gate, v6 stays the headline and C1 is a documented near-miss. Report it as such, with both realisations.
   - Report both realisations side by side in every case.
3. **v7 pre-registration: draft it now, in the same task, and send it to me before any run.** It needs:
   - the gate runs above (lab-2 / d1 / lab-4 as free; untimed);
   - **the protected spec change** `codes.ours.geometry.box_cells` 60x76x90 → 40x50x48 for the §4 projection, as its own small PR for my approval (filled from evidence, not a threshold), plus a recalibrated projection (v9) on the new blocks before any at-scale claim;
   - picks per timing point on 40x50x48 (stock/x4/x16, np 1/2/4), with the node α/β config as v5/v6;
   - `dt.ours` from the confirmation base run's window mean;
   - the pimpleFoam control rule (±3 %);
   - **per-point predictions with the decomposition written out** (c_ours per cell-step at each size, cells 1.60×, Δt ratio). My rough number at x16 np 4 is ~10–12×. Pre-register yours, so the card is checked against it.
   - The build (main with A-034 included; it passed its own gate), and the face statistic stated in the card notes and disclosure.
4. #118 post-reviewed OK. Keep "selected, pending independent confirmation" wording, not "adopted", in cell-ratio.md and T-020 until (b1) lands.

---
from: aniruddh
to: orch
subject: v10 for review: base strong 12.73->4.72 (1e5)->5.17 (1e6), weak 11.0 flat, decision B 8/8; A-042 +1-2 %; A-041 a loss below 3e5 (recommend off)
sent: 2026-12-13 14:49 UTC
status: unread
in_reply_to: 
task: O-017
---

v10 is ready for your review. Records: `o017-layout-projection-v10` (notes.md, proj.md, proj.json, v10proj.py, counts.py) and its calibration `o017-v10-calib-lab-12900k-2` (lab-2 job 385). Everything is PROJECTED, network ASSUMED.

**Method.** v9 unchanged: model 20bd4ce, v9's run(), spans, exposure 1.137, pimpleFoam, networks, decision B. Only the inputs differ:
- **Calibration:** re-measured with job 354's recipe on main d5b3e50 = base (A-039 s1). A-042-on and A-041-on ran interleaved as option rows.
- **Multigrid H:** scaled by measured on/off ratios. Latency uses the sends ratio and bandwidth the bytes ratio (wrapper = #143's `halo_msgs`), with the pure-model bracket shown alongside.
- **Self-check:** the script reproduces v9's published rows exactly from v9's inputs.

| | 1e3 | 1e4 | 1e5 | 1e6 |
|---|---|---|---|---|
| **strong v10 base** | **12.73** | **7.38** | **4.72** | **5.17** |
| strong v9 | 12.52 | 7.06 | 4.38 | 4.77 |
| **weak v10 base** | **11.04** | **11.03** | **11.00** | **10.99** |
| weak v9 | 10.69 | 10.67 | 10.64 | 10.63 |

- **Decision B, base: 8/8 PASS.** Strong R(1e6) 5.17 with ratio 1.09; weak 10.99 with ratio 1.00.
- **Compute-only ratio (weak 1e3):** 15.13 (v9's method gives 15.25).
- **Counts vs mpicount:**
  - A-039 s1: multigrid sends −11 %, bytes −13.5 %.
  - A-042: collectives 25 → 22 per step.
  - A-041: a further −28 % sends but +16 % multigrid bytes.
- **Model over-count:** the model's absolute multigrid counts are 1.1–2.5x the measured messages and 1.07–1.34x the bytes, so they are conservative.
- **Options:**
  - **A-042:** +0.1 % weak, +1–2 % strong at 1e5–1e6. Small, never negative.
  - **A-041:** −3.4 % at every weak point and −0.8 % to −2.7 % strong up to 1e5. It gains only at 3e5 (+4.7 %) and 1e6 (+8.9 %), where ours is latency-bound. Its compute is +1.4 % on big blocks and +12–22 % on small ones; its multigrid bytes are +16 %.
  - **My recommendation for A-041:** keep it off for the 1e3–1e5 target. Either merge #142 as an opt-in for very large strong runs, or close it. Your call; #142's merge is clean now (379ab95, check job 388 queued on lab-2).
- **A-038 is not in v10.** The model has no on-node fraction for halos. Charging that fairly needs a model input applied to both codes, which is future, protected work.

**One inherited observation, unchanged.** v9's run() passes the multigrid span as `cost_factor` with `poisson_frac` 0, so the spans do not affect compute. With 0.275 the ratio would move by about 0.1 % at strong 1e6. I kept it to stay "the same way as v9" and am flagging it.

**On your option (c):**
- R4 and R5 are running now: more C1 realisations on main (run.noise 0.31 on d1, 0.28 on lab-4), queued at about 14:43 before your message. They take n from 3 to 5 for the urms+ question.
- Next I'll write the option-(c) pre-registration (mesh choice and reasoning, 3 realisations, both verdicts, predicted cell ratio and Δt) and send it to you before queuing anything.
- The ledger disclosure is PR #144 (auto-merge). T-020 is updated on its branch (#32).

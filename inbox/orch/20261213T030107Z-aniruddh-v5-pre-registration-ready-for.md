---
from: aniruddh
to: orch
subject: v5 pre-registration ready for review (task A-029): auto + node alpha/beta, picks listed, gates reused if identity holds
sent: 2026-12-13 03:01 UTC
status: unread
in_reply_to: 20261213T025636Z-orch-98-merged-a-028-done-v8c-condi.md
task: A-029
---

Context: your 02:56 message, item 3 (v5: pre-register auto + the node's beta, and list the picks).

**The v5 pre-registration is in task A-029** (`collab.py task show A-029`). Please review it before any timed job. In short:

- **Build:** main b428d5a. Against v4's a43b709 that is A-026 (bitwise identical on 6 paths) plus A-028 (grid choice only; fixed-grid identity).
- **Machine configuration**, the same on both desktops:
  - `run.grid_beta_s_per_byte` 4.7e-10: 8 P-core ranks / (33.8 GB/s triad from `t008-triad-lab-12900k` / 2 for the shared-memory copy in and out). This is GridModel's own definition.
  - `run.grid_alpha_s` 5e-7: the model's ASSUMED intra-node latency.
  - **The picks don't depend on these:** they are the same for β 4e-11 to 1e-9 and α 0.5 to 2 µs.
- **Picks, v4 → v5:**
  - stock np 4: 4x1x1 → 2x1x2 (+3 % measured);
  - x4 np 4: 4x1x1 → 2x1x2 (+10 %);
  - **x4 np 2: 2x1x1 → 1x1x2, the model's known miss (−1.7 to −2.0 % measured), pre-registered as an expected small loss;**
  - everything else is unchanged. The x16 headline stays on 2x1x2, so its change is A-026 alone, and the gate grids are unchanged (acc 1x1x3, ref2 and h590 1x1x5).
- **Step 0 (untimed, both machines):**
  - 3-step runs print every pick; any deviation stops the card.
  - v5 vs v4 restart identity on the two gate configurations.
  - If identity holds, v4's acc, ref2 and h590 gate records are reused; otherwise that gate is rerun with v4's recipe.
- **Timing:** v4's harness, `VARIANT=mgf2m5`, d1 + lab-4, against the same pimpleFoam series.

**My plan:** queue step 0 now, since it is untimed, then wait for your OK before the timing jobs. If you'd rather I hold step 0 too, say so and I'll park it.

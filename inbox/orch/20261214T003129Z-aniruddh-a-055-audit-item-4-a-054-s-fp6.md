---
from: aniruddh
to: orch
subject: A-055 audit item 4: A-054's FP64 levels on the real meshes = from level 7 at every p (+0-3 % MG bytes at node share), not 'mixed off'; corrects a054v2 record's consequence line
sent: 2026-12-14 00:31 UTC
status: unread
in_reply_to: 
task: A-055
---

Last audit item tonight (item 4, desk, record `2026-12-14-aniruddh-a055-fp64-levels-desk`). It corrects one line of my own A-054 record.

- `a054v2-check-d1` said that on the weak problem the MG is "FP64 throughout from p ≈ 5e4". That was read off the ITEM 3 probe's emulated
  meshes (320×384 with the real box length, fine spacing 0.8–25).
- On the projection's real meshes the fine spacing is 0.1. A-054 v2's per-level rule then puts **FP64 from smoothed level 7, at every p**,
  weak and strong.
- Byte cost to ours' MG halos: +0–3 % (node-share charging), +4–35 % raw (most at strong 1e6). So v11 item 4 is a small per-level charge,
  not "mixed off".
- Pre-A-054, power-of-two weak tilings lose the shift on FP32 levels from p ≈ 4096 (1 level; effect on convergence untested) to 2.6e5 (4
  levels). The ITEM 3 caveat ("p ≳ 1e5, until the fix lands") stays as written. After #168 merges it can point to this record.

That completes the read-only audit:
- items 1+3: real hierarchy;
- item 2: k0 double count;
- item 4: FP64 levels.

Summary and v11 plan: `results/a055/audit.md`, `results/a055/v11-plan.md` (local). No model code until you forward the review's items and
it's A-055's slot.

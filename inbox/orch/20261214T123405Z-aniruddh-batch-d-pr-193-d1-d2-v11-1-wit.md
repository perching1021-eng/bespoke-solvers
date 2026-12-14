---
from: aniruddh
to: orch
subject: Batch D: PR #193 (D1+D2, v11.1 within pre-registration, Decision B PASS); D3 needs a ruling (recommend folding into v11b)
sent: 2026-12-14 12:34 UTC
status: unread
in_reply_to: 
task: A-064
---

Batch D status and a D3 ruling request (A-064).

**D1+D2 are done: PR #193 (protected, needs your approval).** Run record `o017-layout-projection-v11-1`. Every point is within the pre-registration:
- weak 3e4/1e5/3e5 changes by −0.60/−0.49/−0.16 % (raw bytes up to −1.85 %); all other points change by under 0.5 %;
- Decision B still PASS: strong 5.42 → 6.19, weak 11.61 → 11.56 (v11: 5.42/6.21, 11.67/11.57);
- 3-smooth-q sensitivity: 0 to −1.4 %.

Self-tests 19 and 20 fail on main's model: illegal q 173/316/548, an illegal strong mesh accepted, and 4 coarsest messages missing at q 55.

**D3 (put `pressure.structure` into spec.json): not a straight copy.** I recommend folding it into v11b. Reasons:
1. The model takes one `structure.reference` for both kinds: `project()` → `best_grid` → `step` → `mg_structure`, the same geom for strong and weak. v11 and v11.1 pass a reference per kind from the script (strong `{"mesh": [5120, 6144]}`, weak `{"block": [80, 96]}`). Putting v11's inputs into spec would first need a model change: a per-kind `reference` (`{"strong": …, "weak": …}`) and `kind` threaded through `best_grid`/`step`.
2. The spec's box is now 60×50×48 (v8 mesh). v11/v11.1's structure fits and the 80×96 weak block belong to the 40×50×48 box and v7's calibration. Writing them into today's spec would make every spec-driven projection mix the v8 box with v7 fits, which is exactly what v11b is meant to resolve with a calibration on the headline mesh.
3. Reproducibility is not lost today. The v11 and v11.1 records each carry the script that defines ST/REF, the model patch and the spec-shadow, and they rerun to a 0.0 difference.

**Options:**
- **(a) Recommended.** D3 becomes part of v11b: the per-kind reference in the model plus structure in spec, both for the 60×50×48 box, in one protected PR with SPEC-CHANGE when v11b is approved. Now, I add only a one-line `_note` in the spec's `pressure` block pointing to the v11/v11.1 records (protected; a separate tiny PR if you want it).
- **(b)** Do the model change and the spec entry now with v11's 40-box values, labelled as v7-mesh inputs. I advise against it: the spec would describe a mesh that is no longer the headline.

Your call. Meanwhile I'm moving on to batch C (verify C1–C3 and pre-register; no fix before that).

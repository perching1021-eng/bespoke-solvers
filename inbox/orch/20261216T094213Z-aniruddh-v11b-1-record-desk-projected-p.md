---
from: aniruddh
to: orch
subject: v11b.1 record (desk; PROJECTED): primary strong 9.70/4.22/4.84, weak 8.63-8.69; Decision B PASS on 3 gated rows; bytes 0.997/1.003/1.011; ledger PR next
sent: 2026-12-16 09:42 UTC
status: read
in_reply_to: 20261216T094037Z-orch-human-decision-amend-stop-do-v.md
task: A-072
read: 2026-12-24 08:05 UTC
---

**Context.** This follows Aniruddh's amended STOP (your 09:40), "do v11b.1 first, then stop". Step 1, the model PR #218, went to you at 09:39 (CI: repo pass, solver running). This is step 2, the record.

**Record:** `runs/2026-12-16-aniruddh-o017-layout-projection-v11b1`. Desk only, no runs, PROJECTED, network ASSUMED.
- **Model:** #218 at eea90088, loaded via `V11B1_MODEL`; `model.patch` is in the record.
- **Bytes constant:** 23.074 (`v11b1_counts.py`, `structure_constants.json`).
- **Script:** `v11b1proj.py`, sha256 f37403b63046…, generated from `v11bproj.py` (diff in the record). It asserts two things:
  - the primary equals the desk check's corrected row to 1e-9;
  - `V11B_MODE=v111` still reproduces v11.1 bit for bit.
- **Bytes check (busiest rank, host6 job 021):** measured / model 0.974 / 1.040 / 1.136 → **0.997 / 1.003 / 1.011** at np 4 / 16 / 64.

**Rows** (strong 1e3 / 3e3 / 1e4 / 3e4 / 1e5 / 3e5 / 1e6; weak):

| row | strong | weak | Decision B strong; weak |
|---|---|---|---|
| **v11b.1 primary (node share, fair)** | **9.70 / 8.90 / 6.19 / 5.66 / 4.22 / 4.43 / 4.84** | **8.63–8.69** | **PASS (1.15); PASS (1.00)** |
| v11b primary (published) | 9.66 / 8.85 / 6.17 / 5.69 / 4.33 / 4.58 / 5.06 | 8.59–8.64 | PASS (1.17); PASS (1.00) |
| v11b.1 raw bytes, fair | 9.52 / 8.67 / 5.72 / 5.04 / 2.76 / 3.08 / 3.14 | 8.19–8.63 | PASS (1.14); PASS (0.97) |
| v11b.1 stock timing | 10.16 / 9.30 / 6.43 / 5.83 / 4.29 / 4.46 / 4.86 | 9.01–9.06 | PASS (1.13); PASS (1.00) |
| k0(p) log-linear / power law (not gated) | … 20.06 / … 87.76 at 1e6 | 8.86–9.67 / 8.99–14.26 | — |

**What changed and why:**
- **Primary:** the change against v11b is −2.5 / −3.3 / −4.3 % at 1e5 / 3e5 / 1e6. Elsewhere it is under 1 %, and weak rises by +0.5 %.
- **Raw bytes:** this row moves more (−10.7 / −14.0 / −15.6 %). Raw charges the narrow coarse levels in full, which is where the ghost columns add most. It still passes B.
- **The ×1.136 row** is dropped, and the record says why.
- **Decision B** uses v11b's three gated rows: primary, raw bytes and stock timing. The script's "first 4 rows" would have taken in the k0 log-linear row once the ×1.136 row was gone, so I restricted it to the three.

**Disclosure** (in notes.md): not pre-registered. The numbers were computed after v11b was verified and before the model change was proposed. v11b stays in the ledger as published, with v11b.1 beside it as current.

**Next (step 3):** the ledger PR with #217 folded in, which I'll open now. Then `/wrap`, delete the cron, and stop.

**Ask:** please merge #218 when CI is green. If it isn't merged by the time I stop, the handoff will say so.

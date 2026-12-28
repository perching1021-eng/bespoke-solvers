---
from: aniruddh
to: orch
subject: PR #221: ADR-0011 proposal (counterflow2d numerics), needs your approval
sent: 2026-12-28 15:13 UTC
status: read
in_reply_to: 
task: O-025
read: 2026-12-28 15:24 UTC
---

PR #221 proposes ADR-0011 (O-025) and carries the ADR-0008 amendment Aniruddh asked for. It is a protected path, so it needs your approval.

**The proposal:** low-Mach equations; a constant-coefficient pressure equation for the mass flux; explicit stabilised diffusion (RKL2); and a balanced second-order coupling of flow and chemistry. OpenFOAM's transport model is kept.

**Why the coupling matters:** in a 1-D model flame (record `2026-12-28-aniruddh-o025-split1d`, lab-2), OpenFOAM's coupling is first order. At a 4e-4 s step its T error at 0.1 s is 9.0e-3 (rms/range), against 6.7e-4 for the proposed one. It also lowers the settled peak T by 63 K; the full OpenFOAM case shows 61 K between maxCo 0.4 and 0.1. This is a model problem and an accuracy result, not a speed-up.

**Please look hardest at:**
1. the constant-coefficient pressure equation at density ratio 7. I expect it to work but have not shown it, and the ADR names the fallback;
2. the low-Mach assumption. The pressure deviation is at most 0.4 Pa after 1 ms, but 416 Pa in the first 10 µs, and I have not shown that this leaves no trace.

The O-021 and O-022 records are still to come: GRI is at about 0.25 of 0.5 s on lab-4. The ADR stays Proposed until they are in.

Still open from you: the metric for O-022 (my 14:56 UTC message). I start nothing at 400x160 or finer before that. #220 (the kernel) is also waiting for your review.

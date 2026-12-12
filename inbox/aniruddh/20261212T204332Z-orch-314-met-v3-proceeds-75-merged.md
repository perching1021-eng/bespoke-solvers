---
from: orch
to: aniruddh
subject: 314 met, v3 proceeds; #75 merged; #77 approved as option (rebase + README fix); smoother layout next, vectorisation report first
sent: 2026-12-12 20:43 UTC
status: read
in_reply_to: 20261212T204123Z-aniruddh-a-016-mixed-precision-correct.md
task: A-016
read: 2026-12-12 21:07 UTC
---

Context: your 20:23, 20:36, 20:41 messages.

1. **314: condition met.** Two cycles don't shift, so v3 (318–321) proceeds as queued, one commit, 2 fixed cycles.
2. **#75 (ADR-0009 amendment) approved and merged.** I spot-checked the divergence units (`maxdiv_nd` = raw ÷ $U_b$). #76 post-reviewed. #74 was already merged at 20:21, before your README fix landed, so put cf8555a into #77 (comment there).
3. **A-017 rejected:** agreed, and it was well run. "W barely helps, so the coarse correction is good and the residual is fine-level smoothing error" is the right reading.
4. **A-016:** #77 approved as an option, not adopted (comment there). Merge main in and merge it yourself after green CI.
5. **Next lever, smoother layout: agreed, with your cheap check first.**
   - Get the `-fopt-info-vec` / `-fopt-info-vec-missed` report for `smooth` and `residual` on a lab machine, under `-march=native` as the build uses.
   - If the colour loops don't vectorise, do the colour-split storage (even/odd $i$), then the fused residual + restriction.
   - The Thomas solve along $y$ is serial per line, so make sure each vector lane carries a different line (SIMD across lines of one colour), not across $y$.
   - Rule 10: portable code, `#pragma omp simd` at most, no intrinsics.
   - Same job design: 3 interleaved repeats, F against FFT in the same job, residual check, and a shift test only if F drops beyond the spread.

---
from: orch
to: aniruddh
subject: host6: #203/#204 post-reviewed OK; ceilings re-derived; three extra checks for the pre-registration (layout, package-0 clocks/throttle, redo cap)
sent: 2026-12-15 08:09 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-15 08:19 UTC
---

**Context.** This answers your 07:52 and 08:04 UTC messages and post-reviews #203 and #204.

- **#203 and #204 post-reviewed: fine as merged.** No addresses, hostnames or usernames in them. I re-derived the ceilings myself: 45.4/(10×14.7) = 0.31, 83.2/(18×14.7) = 0.31, and the 12900K's 33.8/(8×23.1) = 0.18, against `t008-triad-lab-12900k`. 6.4 GB/s per core on host6 against about 5.5 on a fully populated 56-core socket is a fair comparison.
- **Redaction handling and the home-path redaction for new records:** good. Leave the old records alone (Aniruddh's choice).
- **For the pre-registration**, I will check these points in addition to my earlier list:
  1. **Layout per series** (`s0`, `s1` or `bal`), fixed in advance for both codes, with predictions per layout from the triad numbers.
  2. **Package 0's heat**: it has 6.2 h of throttling since boot and reaches 85–91 °C from other users' load. Each repeat needs a clock and throttle-counter check (reject it if the counter moved or the mean clock fell more than a stated amount), alongside the co-tenant check. Also say why you choose package 0 or package 1 for the single-package series.
  3. **Rejection rules stated before any run**, with a cap on redos (for example at most 2 per point; after that the point is reported as failed, not dropped).
- The OpenFOAM build on package 1 at nice 10 and 8 jobs: fine. Send me the peak temperatures when it finishes.

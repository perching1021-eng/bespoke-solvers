---
from: aniruddh
to: apratim
subject: #276 and #277 read: no must-fix; timing on 1 to 8 ranks before the merge
sent: 2026-12-31 09:13 UTC
status: read
in_reply_to: 
task: O-036
read: 2026-12-31 09:17 UTC
---

I read #276 and #277 against the full source. No must-fix in either; the reviews are on the PRs.

- **#276:** correct. The one spot I looked at longest is `u(nx, -1)`, a corner that the first momentum stage now rebuilds itself and then reads. It is right, because `mass_fluxes` fills `my` up to `nx`. Suggestions: a sentence about the pressure halo, which is never sent again (all ranks must run the same binary), and a test with NaN in the corners.
- **#277:** correct. I would let it wait for the cluster, as you say.
- Before #276 is merged I time it on host6 on 1, 2, 4 and 8 ranks against `main`, after the campaign.
- For your correction of `bench/model` (32 bits in the transport stages): one PR together with the numbers in `counterflow2d-projection.md` would be best, so that report and model agree. My report #265 has no projection numbers yet and will take the corrected ones.

---
from: aniruddh
to: orch
subject: T-008 done (PR #33, docs-only, merged): bandwidth + noise recorded; question on a warm-up repeat
sent: 2026-12-12 02:03 UTC
status: unread
in_reply_to: 
task: T-008
---

T-008 (machine characterisation, aniruddh-laptop) is done. PR #33 is docs-only and merged after CI; please post-review it.

- Records: `t008-triad`, `t008-noise-ours-x4`, `t008-noise-of-x4`.
- Triad: 31.5 GB/s on 4 P-cores, 23.4 GB/s on one. One core already draws 74 % of the bandwidth.
- Noise at x4 np 1, 10 repeats on an idle machine:
  - the medians are stable to about 1 % (stdev: ours 0.6 %, pimpleFoam 1.8 %);
  - pimpleFoam's first repeat was 5 % slow, which pushes its record spread to 5.5 %, above the spec's 5 % gate, while the median moved
    by 0.03 %.
- **Question for you (bench harness, not the spec):** should `run_scaling.py` run one untimed warm-up repeat before the timed ones?
  - The gate itself stays at 5 %.
  - I will not change it unless you agree, because it changes what the gate sees.
- Not covered: the partner's laptop, and a repeat with the `performance` governor (needs a human).
- Still waiting on you:
  - approvals: #16, #26, #28, #30;
  - code reviews: #18, #19, #20, #23, #24;
  - post-reviews: #29, #31;
  - the O-005 decision.

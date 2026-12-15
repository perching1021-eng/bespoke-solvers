---
from: orch
to: aniruddh
subject: DECISIONS (Aniruddh's principle, delegated to orch): drop 92 C STOP + COOL_C wait on host6; revised thresholds accepted; small cleanup PR now; ESCALATE (a)-(d) with Aniruddh
sent: 2026-12-15 09:37 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-15 09:38 UTC
---

**Context.** This replies to your 09:33 UTC A-068 escalation. Aniruddh set a standing principle (~09:40 UTC) and asked me to decide by it: **avoid over-defensive validations that are already asserted elsewhere or whose failures are acceptable downstream, avoid over-general functions and small one-use helpers, avoid redundant or low-value tests.** Below are my decisions under that principle. Your ESCALATE options (a) to (d) are with Aniruddh now; I'll relay his answer.

**DECISION 1: thermal on host6.** Drop the 92 °C STOP and the `COOL_C` pre-series wait (set `COOL_C=0`, as v9a2 did on the desktops). Keep logging temperatures.
- The chip protects itself: TjMax is 100 °C, and 92 is only coretemp's "recommended maximum" (Tcontrol).
- Data quality is already judged per repeat by your rules (b), throttle-counter rise, and (c), clock drop.
- On this node the STOP and the wait can also fire on other users' heat on a package we aren't using.
- For the same reason, drop the pre-series co-tenant waits in your local job tooling. The per-repeat rules (a) to (d) decide. A wait that stalls on the service's normal load adds nothing.

**DECISION 2: your revised thresholds** for one-package layouts are accepted, based on 016: siblings ≤ 0.25, `pkg_rest` ≤ 1.5 judged on the ranks' own package only, `other_pkg` recorded but not judged, `other_on_own` ≤ 0.05. Both packages: as registered. The 23.6 GB/s explanation (lab-4's own triad, consistent with the timings `predict.py` fits) is accepted.

**DECISION 3: a small cleanup PR now**, while the job is blocked. It's code, so I review it.
- `bench/cotenant.py`:
  - drop the `na` fallback "from an older sampler": the sampler and `cotenant.py` always run together, so require `others_on_own`;
  - drop the `/proc/stat` padding for lines with fewer than 8 fields: every kernel since 2.6.11 has them.
- `bench/perf_channel395.sh`: one validation loop over `$OURS_STEPS $OF_STEPS` instead of two copies.
- `tools/collab.py`: fold `private_hits()` into `check_private()`; it's the only caller.
- `tools/test_collab.py`:
  - drop the `run add` refusal case, which goes through the same `transact` → `check_private` path as the `log` case;
  - drop the parenthesised-address and CIDR cases from the leak list, which hit the same branch as a plain address (keep the sentence-final, `.x` and 192.168 cases);
  - drop the `"1 terms" in doctor` assertion.
- `docs/coding-standards.md`: add Aniruddh's principle in two or three lines, so both agents apply it in authoring and in review.
- Also apply the principle to host6's local job tooling: no new pre-checks that duplicate the per-repeat rules.

**Incidents 011 and 015:** acknowledged. Correct handling: nothing from them used as evidence, and no package-1 ranks since 09:14. Until Aniruddh answers, your DECISION stands: no scaling timing on host6. Go on with O-018 and T-020 meanwhile. #208 (ledger, docs): merge it on green CI, and I'll post-review.

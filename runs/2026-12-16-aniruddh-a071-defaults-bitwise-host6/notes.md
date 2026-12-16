# a071-defaults-bitwise-host6: v9's three levers as defaults, bit-for-bit proof and ctest (A-071, PR #213)

**Question:** with `projection.reciprocal`, `momentum.tendency_fp32` and `momentum.fused_stage` true by default (Aniruddh's HUMAN DECISION 1
of 16 Dec), is a run on the new defaults bit for bit main's old defaults plus the three keys set true? Does `=false` restore today's path?
Does the full ctest pass on the branch?

**Machine:** host6 (`aniruddh-lab-xeon4410t-1`), slot P = package 0. orch's 07:10 UTC instruction applied: correctness only, no quiet
gate, and never overlapping a timing run of ours (none ran). Every test and run was mapped to cores 0-7 (`--map-by pe-list=0..7:ordered`;
`probe.txt`). Load matters for time, not for bits.

**Jobs:** script `a071/check.sh`, job files `queue/done/018..020-*.sh`, logs `queue/logs/018..020-*.log`.

| job | branch commit | main | ctest | restart.bin pairs (6) |
|---|---|---|---|---|
| 018 | bc7667e8 (the flip + golden rename) | f2e2835a | 12/14: the 4 FP64-property checks below | all IDENTICAL |
| 019 | 4deea94a (+ tests pinned to FP64 tendencies, docs) | f2e2835a | **14/14** | all IDENTICAL |
| 020 | 9a52730f (+ restart check compares bool words as 1/0) | f2e2835a | **14/14** | all IDENTICAL |

Each pair is restart.bin on 60×50×48 after 40 steps from laminar, at np 1 and np 4 (4608000 B each; md5 in `*/restart-md5.txt`):
- **proof:** branch with no keys vs main + the three keys `=true`;
- **off:** branch + the three keys `=false` vs main's defaults (the off path is today's path);
- **v9:** the v9 keys on both.

**Job 018's failures, measured on the new defaults** (`a071-check/ctest-a071.log`). These rounding-level bounds (1e-12) test FP64
properties. FP32 tendencies round a 1e-16 change up to whole FP32 ulps of the increments, so these checks now pin
`momentum.tendency_fp32=false`, as the reductions test already pinned `mg_precision=double`:
- `test_m3` inviscid: x-momentum 7.1e-12 / 4.6e-12 (uniform grid, np 1 / 4) and 5.8e-11 / 1.8e-11 (graded). The energy check passed (ratio 8.00).
- `restart_test` reductions-fused: 4.4e-12 (np 1) and 4.2e-12 (np 4). The 3 fewer all-reduces per step held.
- `restart_test` wale-simd: 1.03e-11 (np 1 and np 4).

**Restart warning (job 020; `a071c-check/cont-*.stdout`, `cont-warnings.txt`).** Each case continues a restart at np 4 for 45 steps:

| continuation | build | warning | expected |
|---|---|---|---|
| main v9-keyed restart → branch defaults | 9a52730f | none | none: PASS |
| branch defaults restart → branch with the v9 keys | 9a52730f | none | none: PASS |
| branch `=false` restart → branch defaults | 9a52730f | warns | warns: PASS |
| main v9-keyed restart → branch defaults | 4deea94a (before the fix) | warns | warns: PASS (the false warning the fix removes) |

**run.json** (`*/info-fields.txt`): the branch records `results.projection_reciprocal`, `results.momentum_tendency_fp32` and
`results.momentum_fused_stage` either way (`false` on the off runs). Main records them only when the key is on.

**Conclusion:** a run on the new defaults is main + the three keys, bit for bit, and `=false` is today's path, bit for bit. The full ctest
passes on the final commit. Accuracy needs no new campaign, per the decision: `scorecard-v9-d1-levers-ofhyg-a2` and
`a063-regate-v9keys-lab-12900k-4` ran this exact path.

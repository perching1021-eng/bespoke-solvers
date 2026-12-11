## Question
A-007: what does re-checking the CFL every step cost, against every 10 steps? The max CFL drifts 15–20 % within 10 steps (per-step trace
`results/a007/trace.stdout`: 1.15 → 1.45 between two checks at target 1.2), so a 10-step check cannot hold a target.

## Setup
- Binary `b588cb3-dirty` (A-007 code). Mesh 40 x 50 x 30, WALE, 2 ranks x 12 threads, `--bind-to none`, 400 steps from
  results/a001/new/restart.bin, `--set time.cfl=1.2`, no statistics, no logging inside the run.
- `time.cfl_every` 1 and 10, alternated, 3 repeats each. 1-minute load before the series was 0.31, after it 0.67 (quiet).

## Result
| `cfl_every` | time per step (ms), 3 repeats | `reduction` timer per call | calls |
|---|---|---|---|
| 1 | 8.339, 8.254, 8.187 | 87 µs | 396 |
| 10 | 8.480, 8.227, 8.113 | 93 µs | 40 |

The mean $\Delta t$ is 0.3488 vs 0.3480.

## Conclusion
- A per-step check costs one sweep over $u, v, w$ plus one 8-byte global max: 87 µs, about 1 % of the step on this laptop. The
  difference in wall time is inside the repeat spread.
- At the target scale, the sweep shrinks with the local block, and the reduction adds one latency-bound allreduce to the ~3 per step.
  The 12 all-to-alls per step dominate. The sweep could later fuse into the convection kernel (card `fused-rk-stage-kernel`).
- Default `time.cfl_every = 1`.

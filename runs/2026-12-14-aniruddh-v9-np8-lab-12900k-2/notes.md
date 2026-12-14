# v9 np 8 curves on `aniruddh-lab-12900k-2` (job 491): ours and fair-timing pimpleFoam at 8 ranks

**Question.** These are the np 8 points of the v9 strong-scaling curves, from orch's polish list (04:09 / 04:11 UTC, 14 Dec). They are **not on the card**, whose points are np 1, 2 and 4. This is a timing record, not a speedup claim.

**Setup.**
- Same build, keys and harness as `v9-timing-lab-12900k-2` (c87748cd; COOL_C 50; 5 repeats). ours' stock ran at 4668 steps (the lab-2 amendment).
- 8 ranks, one per core, on the 8 P-cores (cores L0–L7; `job/bindings-np8.txt` and `job/lscpu-e.txt` in `v9-timing-lab-12900k-2`).
- These points describe this machine only (CLAUDE.md rule 10).
- pimpleFoam: fair timing (`OF_TIMING_HYGIENE=1`).

**Results.** Median time per step, ms; warm-up excluded. Package throttle count was 0 throughout.

| code | size | median ms/step | spread % | 5 runs in order (ms) | steps | run wall s |
|---|---|---|---|---|---|---|
| ours | stock | 3.888 | **11.82** | 3.502 / 3.492 / 3.888 / 3.953 / 3.928 | 4668 | 16.3–18.5 |
| ours | x4 | 16.829 | 0.81 | 16.781 / 16.829 / 16.912 / 16.820 / 16.877 | 540 | 9.1–9.2 |
| ours | x16 | 87.301 | 0.21 | 87.167 / 87.437 / 87.301 / 87.338 / 87.188 | 173 | 15.2 |
| pimpleFoam | stock | 20.870 | 0.91 | 20.845 / 20.870 / 20.894 / 21.014 / 20.870 | 420 | 8.8–8.9 |
| pimpleFoam | x4 | 132.308 | 0.49 | 132.821 / 132.821 / 132.308 / 132.051 / 132.051 | 45 | 6.1 |
| pimpleFoam | x16 | 891.053 | 0.52 | 895.263 / 891.053 / 891.053 / 889.474 / 888.947 | 25 | 23.2–23.4 |

- **Ours' stock np 8 is bimodal** with no throttling: 3.49–3.50 against 3.89–3.95 ms.
  - lab-4 shows the same two groups (3.46–3.49 against 3.86–3.93 ms; `v9-np8-lab-12900k-4`).
  - So the stock np 8 point exceeds the spec's 5 % spread on both machines.
  - The x4 and x16 points are clean on both machines, and lab-2 and lab-4 agree within 0.3 % at x4 and x16.
- **Machine state:**
  - ours: package 37 → 50 °C (stock), 49 → 50 °C (x4), 45 → 52 °C (x16);
  - pimpleFoam: 38 → 51 °C (stock), 51 → 53 °C (x4), 45 → 53 °C (x16).

pimpleFoam stdout files over 40 kB are cut to their first 30 and last 60 lines.

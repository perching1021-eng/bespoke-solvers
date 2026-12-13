# O-017 v10 calibration: ours' compute on v9's sized blocks, current code, three binaries interleaved (lab-2 job 385, `aniruddh-lab-12900k-2`)

**Why.** Projection v10 is v9 with the network-stack items of 13 Dec (orch's overnight plan, "done the same way as v9"). v9's
calibration (job 354, `o017-v9-calib-lab-12900k-2`) measured the v7 binary. v10 re-measures the same blocks with v9's recipe on the
current code, with the opt-in items as separate binaries, interleaved so drift falls evenly on them.

**Recipe** (`385-X-v10cal-m2.sh`, log `job-385.log`, 14:37:25–14:46:43 UTC): job 354's recipe unchanged.
- np 4 on 2x1x2, 1 thread, pinned, mpicount on, no injection; v7's keys (mg mixed, 2 fixed V(2,1)).
- Blocks b8 ... b96 and x22 (Ny 50, 40x50x48 box spacing), step counts as job 354.
- Long runs over 3 rounds (block order reversed in even rounds, variant order rotated every block), then one short run each.
- `geometry.calibrate` uses long − short. Untimed for any card.

| variant | binary | keys beyond v7's |
|---|---|---|
| main (v10 base) | d5b3e50: A-039 stage 1 merged (ghost interpolation, default on); A-038 node blocks default on (the identity on one node) | none |
| A-042 | 6a9a057 (= #140's head) | `poisson.reductions_fused=true` |
| A-041 | 993d54b (#142 before its second main merge; the solver is the same as at 379ab95) | `poisson.mg_ca_smooth=true` |

**Time per step, ms, long runs, rounds 1/2/3** (spread = (max − min) / median; the fit uses the median round):

| block | main r1/r2/r3 (ms) | spread | A-042 r1/r2/r3 | spread | A-041 r1/r2/r3 | spread |
|---|---|---|---|---|---|---|
| b8 | 1.059 / 1.118 / 1.115 | 5.3 % | 1.061 / 1.092 / 1.093 | 3.0 % | 1.285 / 1.335 / 1.307 | 3.9 % |
| b12 | 1.916 / 1.963 / 1.972 | 2.9 % | 1.922 / 1.958 / 2.004 | 4.2 % | 2.184 / 2.268 / 2.268 | 3.7 % |
| b16 | 2.927 / 3.052 / 3.062 | 4.4 % | 2.952 / 3.083 / 3.062 | 4.3 % | 3.301 / 3.439 / 3.448 | 4.3 % |
| b32 | 9.434 / 9.879 / 9.915 | 4.9 % | 9.528 / 9.971 / 9.948 | 4.5 % | 9.880 / 10.342 / 10.293 | 4.5 % |
| b36 | 12.446 / 12.913 / 12.930 | 3.7 % | 12.489 / 12.952 / 13.016 | 4.1 % | 12.871 / 13.413 / 13.494 | 4.6 % |
| b48 | 23.521 / 23.824 / 23.787 | 1.3 % | 23.733 / 23.887 / 23.912 | 0.7 % | 24.519 / 24.801 / 24.650 | 1.1 % |
| b64 | 45.061 / 45.188 / 45.183 | 0.3 % | 45.129 / 45.224 / 45.247 | 0.3 % | 46.118 / 46.379 / 46.319 | 0.6 % |
| b96 | 108.700 / 108.836 / 109.177 | 0.4 % | 108.853 / 108.919 / 109.024 | 0.2 % | 110.275 / 110.175 / 111.025 | 0.8 % |
| x22 | 90.311 / 90.352 / 90.571 | 0.3 % | 91.157 / 90.523 / 90.513 | 0.7 % | 91.621 / 91.766 / 91.788 | 0.2 % |

- The small blocks spread up to 5.3 %, as in job 354 (up to 5.5 %): short runs that include start-up. long − short removes it.
- main against job 354 at x22: c_cell 229.0 vs 227.2 ns (+0.8 %). The recalibration alone moves v9's rows by −0.5 % (v10's row "recalibrated, H as v9").
- A-041 costs +1.4 % compute at x22 and +12–22 % at b8–b16, where the first ghost ring is a large share of the block. This agrees with lab-4 job 383's +1.4 % at x16 np 4.
- A-042's compute equals main's (ratio 0.990–1.009). Its collectives per step drop by exactly 3 (25 → 22; x22 19 → 16).

Counts vs mpicount and the projection itself are in `o017-layout-projection-v10`.

# A-041 (A-039 stage 2): 2-deep multigrid ghosts, one exchange per red-black smoothing pair

Branch `aniruddh/A-041-ca-smooth`: db7adf6, merged with main at 993d54b (the diff vs main = A-041's own diff).
Key `poisson.mg_ca_smooth`, **default false**.

What it does:
- Levels with an even global x and z count get ghost depth 2. Each red-black pair takes one 2-deep exchange: colour c is also smoothed in the first ghost ring, then colour 1-c on the interior.
- The rhs ring is exchanged once per new rhs.
- The residual exchange is 2-deep, and the prolongation interpolates 2 rings, so the first post sweep needs no exchange.
- 4 exchanges per V(2,1) level visit instead of 6.

## 1. Bug found and fixed (job 380 → db7adf6)
At ff53a43, results were not bitwise (1.4e-3, even on 1 rank; `380-d1.log`).
- On a periodic axis with an odd global count, the lines on both sides of the wrap have the same colour.
- A 2-deep sweep then smooths each of them from the other's *old* value.
- Fix: such levels (`NxG` or `NzG` odd) use 1-deep sweeps (`caLevel`).

## 2. Bitwise and messages (d1 job 381, db7adf6)
- **ctest:** 100 % (native). test_mg 3i covers 16 modes: mixed/FP64, fused/two-pass, V/W, ghost-interp on/off. On vs off is bitwise, with fewer exchanges when there is more than one rank.
- **restart_test mg-ca-smooth:** np 1, np 4 and np 4 `last` are all bitwise. Halo exchanges per step at np 4 drop 127.3 → 115.3, and with `last` 45.3 → 41.3.
- **restart.bin, on vs off, 40 steps of the v7 keys:** IDENTICAL on 5 layouts in native and generic (`-DCH395_NATIVE=OFF`) builds:
  - stock np 4 auto (1x1x4) and px 2 (2x1x2);
  - x16 np 4 auto, np 8 auto (2x1x4) and np 8 px 4 (4x1x2).
- **Halo exchanges per step:** x16 drops 235.1 → 163.1 and stock 163.1 → 115.1.
- **mpicount, x16 np 8, per rank per step, on vs off** (off = main's state with A-039 stage 1 on):

| layout | Isend/Irecv calls | Waitall | Isend bytes | Allreduce |
|---|---|---|---|---|
| 2x1x4 (auto) | 592 vs 856 (**-30.8 %**) | 294 vs 426 | 7.90 MB vs 7.21 MB (**+9.5 %**) | 7 vs 7 |
| 4x1x2 | 592 vs 856 (-30.8 %) | 294 vs 426 | 7.63 MB vs 7.02 MB (+8.8 %) | 7 vs 7 |

Bytes rise because the 2-deep planes are wider (they carry the second ghost columns) and because of the extra rhs-ring exchange. The coarse levels feel this most.

## 3. On-node cost (lab-4 job 383)
Setup: x16, P-cores (`--map-by core --bind-to core`), v7 keys, 200 steps (warm-up 20), ABBA × 3 = 6 runs per variant.

| np | off: ms/step, median (min) | on: ms/step, median (min) | on/off | mg_comm/step off → on |
|---|---|---|---|---|
| 4 (1x1x4) | 86.00 (85.82) | 87.18 (86.94) | **1.014** | 1.35 → 1.61 ms |
| 8 (2x1x4) | 70.56 (70.51) | 72.11 (72.03) | **1.022** | 2.01 → 2.36 ms |

The spreads (≤ 0.4 ms at np 4, ≤ 0.2 ms at np 8) are far below the differences.
- On one node A-041 costs 1.4–2.2 %. The extra comes from smoothing the ghost ring and from bytes moved through shared memory.
- Its gain is the 30.8 % fewer messages, which pays only where latency dominates.

## Decision
Lands **opt-in** (default false). Whether it pays at $10^3$–$10^6$ ranks is for the v10 projection:
- a latency gain in the strong, latency-bound regime;
- a likely bandwidth loss in the weak, bandwidth-bound regime.

The model must be able to charge messages and bytes separately for multigrid (today one `halo_planes` drives both); that is a protected-path PR.
The on-node compute cost (+1.4..2.2 %) goes into that projection too.

## Files
- `380-d1.log`: the bug.
- `381-d1.log`: bitwise, mpicount.
- `383-m4.log`: timing plus bindings.
- `scripts/`.

## Post-merge check (job 388, lab-2, 2026-12-13 14:47–14:48 UTC)
Branch head 379ab95 (A-041 merged with main 13047de: A-042 #140, A-038 follow-up #141), i.e. the tree that #142 squash-merged.
- ctest: 12/12 pass.
- `restart.bin` IDENTICAL, ca on vs off, with `poisson.reductions_fused` false and true: stock np 4, x16 np 8.
- PR default (ca off, rf off) vs main 13047de: IDENTICAL (stock np 4, x16 np 8).
Log: `388-X-a041m-check-m2.log`.

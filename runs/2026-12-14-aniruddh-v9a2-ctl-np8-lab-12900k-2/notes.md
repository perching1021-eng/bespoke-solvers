# v9 attempt 2, Phase B on `aniruddh-lab-12900k-2` (job 510): the pimpleFoam controls, and ours' np 8 curve points

This is the companion of `v9a2-phaseB-lab-12900k-2`: the same job, tree, harness, fixes and pre-registration (`job/prereg-phaseB.md` there). The two are split only to keep each coord record under 2 MB.

**pimpleFoam control.** x16 np 4, fair timing, with the same fixes as the series: ASLR off and the 60 s pre-burn before every repeat. Three runs went before the series (`ofctl-pre/`) and three after it (`ofctl-post/`).
- Rule, pre-registered: the median of the six runs must lie within ±3 % of this job's own of-x16 np 4 series median.
- Verdict: control runs [0.9305, 0.9284, 0.9321, 0.93, 0.9326, 0.9337] median 0.93132 s/step vs this job's series 0.93263: -0.14 % -> SERIES STANDS

**np 8 curve points: ours stock and x4, not on the card.**
- Same fixes, 5 repeats, 8 ranks on the 8 P-cores.
- These describe this machine only (CLAUDE.md rule 10), and they share the package's power budget with no idle P-core.
- **They are noisy even with the fixes**: spreads of 5.9–21.8 % on the two machines, each from one or two outlying repeats (the table). The fixes were chosen at np 1 and np 4, and they do not make np 8 repeatable.

| what | size | np | median ms/step | spread % | runs in order (ms) |
|---|---|---|---|---|---|
| pimpleFoam control pre | x16 | 4 | 930.53 | 0.45 | 930.5, 928.4, 932.1 |
| pimpleFoam control post | x16 | 4 | 932.63 | 0.20 | 930.0, 932.6, 933.7 |
| ours np 8 | stock | 8 | 3.6852 | 5.85 | 3.507, 3.695, 3.679, 3.723, 3.685 |
| ours np 8 | x4 | 8 | 16.8093 | 8.42 | 16.691, 17.126, 16.809, 18.114, 16.751 |

**Files.**
- `ofctl-{pre,post}/`: run_scaling records, plus each repeat's `clocks.txt` (the pre-burn) and `samples.txt`.
- `ofctl-verdict.txt`.
- `perf-…-v9a2np8/`: the np 8 records, with per-repeat clocks and samples.
- `np8.txt`: harness output.
- Large pimpleFoam stdout files are cut to their first 30 and last 60 lines; the full files are on the laptop.
- Not copied: restart.bin.

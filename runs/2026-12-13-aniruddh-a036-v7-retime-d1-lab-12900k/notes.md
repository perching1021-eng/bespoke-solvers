# A-036 / scorecard v7: the ONE approved re-time of d1's stock size (job 340): **PASS** (spread 0.35 / 2.15 / 1.50 %)

**Why it ran.** In card r0 (`scorecard-v7-a036-r0`), d1 stock np 4 failed the 5 % spread rule (5.7 %). d1's thermal.log puts the
cause on package throttling during those repeats: 97 °C, P-cores at 3.9 GHz, throttle counter +6k. lab-4 was at ≤ 72 °C with 0 events.

**The rule, fixed before the run** (orch DECISION 11:22 UTC, and COOL=1 at 11:44 UTC):
- **One** re-time of d1's whole stock size (np 1/2/4, 5 repeats) with the identical recipe, under VARIANT `mgf2m7r` so job 339's
  record is kept.
- A single cool-down: package ≤ 50 °C from thermal.log, at most 10 min, once, after control-pre and before the stock series.
- If it passes, it replaces d1's stock record in the final card. If it fails, v7 is NOT CLAIMABLE as measured. No second re-time.

**Recipe.**
- Job: `scripts/340-X-a037-retime-d1.sh` (md5 8bb5dc45).
- Harness and build: worktree `wt-a037b` at 3b9111d, build `build-perf-a037` (job 338 / step 0), the same as job 339.
- Keys: mg, mg_guess=zero, mg_tol=0, mg_max_cycles=2, mg_precision=mixed, plus the node alpha/beta.
- Run settings: `MESH=40x50x48 DIMS=auto OURS_ONLY=1 OURS_STEPS="stock=1750 x4=535 x16=260"`.
- `checks.txt` confirms the recipe was identical across repeats and to job 339: steps 1750, cells 96000, grids 1x1x1 / 1x1x2 / 1x1x4,
  MG span 1 / 1.00625 / 1.0375, mixed precision, the same build. The record headers differ only in their derived numbers.

**Timeline (UTC, from `state.txt` and the job log).**

| Time | Event |
|---|---|
| 11:51:34 | Start (load 0.00, package 33 °C) |
| 11:51:35–11:53:40 | pimpleFoam control, pre |
| 11:54:40 | Cool-down satisfied (package 38 °C, sample 11:54:12) |
| 11:54:40–11:58:41 | Stock series |
| 12:00:12–12:02:17 | pimpleFoam control, post |

Governor: powersave (intel_pstate), as in job 339.

**Result.** `perf-aniruddh-lab-12900k-m40x50x48-mgf2m7r/ours-stock/record/record.json`:

| np | median ms/step | spread (rule input: wall_s) | job 339 (r0) | lab-4 (job 188) |
|---|---|---|---|---|
| 1 | 14.224 | 0.35 % | 14.221, 0.57 % | 14.220, 0.62 % |
| 2 | 7.867 | 2.15 % | 7.912, 1.85 % | 7.840, 0.56 % |
| 4 | 5.121 | 1.50 % | 5.213, **5.70 %** | 4.639, 2.92 % |

- The spreads, recomputed from the raw run.json files, match the harness exactly (`checks.txt`).
- The np 4 repeats are 5.144 / 5.178 / 5.101 / 5.102 / 5.121 ms, on one level. r0's np 4 repeats sat on two levels.

**Machine state during the stock series** (thermal.log, 1-min samples, `thermal-job340.txt`):
- Package 71–89 °C; P-cores at 4144–4486 MHz.
- Throttle counter: 189257 → 189260 at 11:58:12, and 189302 at 11:59:12. The series ended at 11:58:41, so it saw between **+3 and
  +45 events**, against r0's +6k.
- The pimpleFoam controls throttled more: about +78 events in the pre control, and +1133 in the post control (11:59:12 → 12:03:13).

**Disclosures.**
1. d1 np 4 is still 10 % slower than lab-4 (5.121 vs 4.639 ms), while np 1 and np 2 agree within 0.4 %. d1 runs hot at np 4 even
   without heavy throttling: 85 °C and 4.1 GHz, against lab-4's ≤ 72 °C. This makes d1's stock np 4 speedup lower than lab-4's, which
   is conservative for ours.
2. **Fairness (orch 11:44):** d1's pimpleFoam stock series (v2-era) was timed without a cool-down, while ours' stock re-time had one.
   d1's stock speedups may therefore carry a small favourable bias. The x16 headline is unaffected: both codes' x16 were timed under the
   normal sequence, and ours' d1 x16 ran hot (75–96 °C).
3. The stock runs last about 9 s, under the harness's ≥ 10 s guideline (as in r0).

**Controls.** pimpleFoam x16 np 4, 3 + 3 runs, median 0.95921 s/step against the series' 0.96316: −0.41 %, so the series stands.

**Verdict, per the pre-stated rule:** PASS. This record replaces d1's stock record in `scorecard-v7-a036`. Job 339's stock record
stays registered in `a036-v7perf-lab-12900k` and r0.

**Checks applied to this pass** (Aniruddh 2026-12-13: the same checks whatever the outcome): `scripts/check_retime.py`, output in
`checks.txt`.

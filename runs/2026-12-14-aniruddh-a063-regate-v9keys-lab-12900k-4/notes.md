# a063-regate-v9keys-lab-12900k-4: Batch C (A-063, PR #196) re-gate on D1 with the v9 keys

**What:** accuracy re-gate of Batch C (C1a symmetric per-cell CFL, C1b diffusion limit, C3 v_rms face rule; C2 rejected).
It used the 488–490 procedure (v9 confirmation): base 60×50×48, refined, and the 590 hold-out, np 4, `time.cfl` 1.0. HUMAN decisions
(Aniruddh, 14 Dec, relayed by orch): "1 + b" (C1a at cfl 1.0, accuracy gates only), then "A" (no v9.1 re-time, provided all three window-mean Δt stay within 1 %).
**Not a timing record. No speedup is claimed.** The card's "CLAIMABLE" timing block reuses v9a2's timing with this Δt: do not quote it.

**Machine:** lab-4 (i9-12900K, P-cores 0-3, queue runner, load < 1.0 at the start of each job). Builds `-DCH395_WARNINGS_AS_ERRORS=ON`:
- 4bdffc2a (#196 + main #192/#195/#197/#199): jobs 534 (D1-395b), 535 (D1-395r), 539 (CFL sample replay);
- 6d0fe968 (= 4bdffc2a + #201, `case.re_tau_target` accepted; bitwise on the headline): job 538 (D1-590).
- ctest 13/14 on every build. Only `solver_golden` fails, on the v9/v9-restart cases. This is expected: C1a changes Δt. The goldens are re-blessed in #196 `--because` this record.

Failed attempts on lab-5 (`logs/536*`, `logs/537*`):
- 536 aborted at start because batch F refused `case.re_tau_target` (fixed by #201).
- 537 THERMAL-TRIP at np 4: wmi5 reached 107 °C at 7 min, so FAILED (machine). lab-5 cannot hold np 4 under 105 °C. Re-run on lab-4 as 538.

**Scoring:** main's `bench/score.py` at 9750540f, spec 559e65a1eaf3, run via `scripts/build_card_a063.py` (a copy of `build_manifest_v9a2.py`
with this record's paths). `card.txt` and `manifest.json` are its output. Verdicts: **accuracy PASS · holdout PASS · refinement PASS**.

| run | ε U+ | ε urms+ | ε vrms+ | ε wrms+ | ε uv+ | Re_τ | window (eddy turnovers) |
|---|---|---|---|---|---|---|---|
| D1-395b (base) | 0.0340 | 0.0408 | 0.0743 | 0.0787 | 0.0233 | 393.4 | 27.1 |
| D1-590 (hold-out) | 0.0472 | 0.0435 | 0.0429 | 0.0603 | 0.0272 | 615.8 (4.4 %) | 20.9 |
| D1-395r (refined) | 0.0231 | 0.0396 | 0.0449 | 0.0514 | 0.0154 | 389.2 | 23.8 |

Change against v9a2 (scorecard-v9-d1-levers-ofhyg-a2), compared with this run's kσ:
- base: −0.0005/0.0099, −0.0026/0.0272, **+0.0030**/0.0127, +0.0076/0.0268, +0.0014/0.0208;
- 590: +0.0015/0.0030, −0.0039/0.0205, −0.0017/0.0171, −0.0096/0.0131, +0.0034/0.0057;
- refined: +0.0041/0.0043, +0.0039/0.0138, +0.0006/0.0141, +0.0024/0.0191, +0.0003/0.0175.

All are within ±kσ. B.3b "not worse" holds on all five quantities: refined minus base = −0.0108, −0.0012, −0.0295, −0.0273, −0.0079.

**Window-mean Δt** = (t1 − t0)/steps over the averaging window (`run.json` results.dt), compared with v9 (jobs 488–490):

| run | job | Batch C | v9 | change |
|---|---|---|---|---|
| D1-395b | 534 | 0.229785 | 0.228350 (488) | +0.63 % |
| D1-395r | 535 | 0.153284 | 0.154467 (489) | −0.77 % |
| D1-590 | 538 | 0.0830914 | 0.0837546 (490) | −0.79 % |

Realisation noise (C1 ensemble R4/R5): 0.67 %. All three are within 1 %, so the condition of decision "A" holds.

**CFL peak sample, corrected/old (new ÷ old)** (`cflsample.out`, `cflsample.py`; job 539 replays the D1-395b window in 8 segments from its spin-up restart).
The replay is deterministic: seg8 is bitwise equal to job 534's final field.
- New/old peak ratio on 9 fields: 1.0664, 0.9904, 0.9560, 0.9650, 1.0037, 1.0037, 0.9975, 0.9046, 0.9092.
- Mean 0.977, sd 0.051, min 0.905, max 1.066. The peak cell's row moves between the walls (rows 3–6 and 42–47 of 50).
- Together with v9's spin-up field from job 529 (1.0797), the sampled range is **0.90–1.08**. Do not quote a single value such as "≈ 1.08".

**Pre-registration outcomes** (msg to orch 2026-12-14 12:40 UTC):
- Every v9 gate still PASSes: **met**.
- ε moves within ±kσ: **met** (see above).
- v_rms ε rises by ≤ +0.001 from C3: **met**. The desk re-score in `c3_rescore.out` keeps the trajectory fixed and swaps only the face rule:
  C3 alone gives +0.0005 (base), +0.0004 (refined), +0.0001 (590). The total +0.0030 on base against v9a2 is mostly a new realisation:
  C1a changes the trajectory, and the old linear rule on this run gives 0.0738, which is +0.0025 against v9a2.
- Δt about −7 % (−5 to −10 %) at cfl 1: **MISSED**. Measured +0.63 / −0.77 / −0.79 %. The −7 % came from one field (v9's spin-up end, new/old 1.0797)
  and assumed the old controller's peak stayed in the same place. Across the window the ratio is 0.90–1.07, with mean 0.977.
  The old low-face-only form is not systematically smaller: it picks the low face of whichever cell peaks, and C1a's face average lowers isolated peaks.
  So the corrected CFL leaves the window-mean Δt unchanged within noise. Consequence: Batch C has no measurable effect on the headline, and v9a2 stays.
- Time per step unchanged: not measured. No timing runs were done, per decision "A".
- C1b (diffusion number) is not binding: 0.24 against the 2.51 limit on the desk field. It was not re-measured on each sampled field.

**Files:**
- `conf/<run>/`: run.json, profiles, log, restart.txt; D1-395b's restart.bin was left out (size).
- `card.txt`, `manifest.json`.
- `cflsample.*`, `c3_rescore.out`.
- `logs/` (queue logs 534–539).
- `scripts/`: `a063conf2.inc` (recipe), the job scripts, `build_card_a063.py`, `c3_rescore.py`.

**Goldens (job 540, lab-4, 14:37 UTC):** `tests/golden/profile-40x50x30-v9.csv` and `-v9-restart.csv` were re-blessed `--because` this record on build 6d0fe968.
The golden test then passed for all 3 cases at np 1 and np 4 (np 4 vs snapshot ≤ 2.45e-9, RTOL_V9 1e-6), and the full ctest passed 14/14.
The snapshots were committed to #196 (md5 d5003322…, c028211e…).

# Scorecard v9, attempt 2 (`scorecard-v9-d1-levers-ofhyg-a2`): CLAIMABLE, 11.29× (lab-4) and 11.28× (lab-2), vs fair-timing pimpleFoam

**Verdict (score.py, spec 559e65a1eaf3).** accuracy PASS | holdout PASS | refinement PASS | perf+replication PASS → **CLAIMABLE**.
- Headline (x16 at the largest common np, 4): **11.29× on `aniruddh-lab-12900k-4`, 11.28× on `aniruddh-lab-12900k-2`**. The two machines disagree by 0 % (limit 25 %).
- All 36 points (2 machines × 2 codes × 3 sizes × 3 np) have spread ≤ 5 %; the largest is 4.72 %. No thermal warnings.
- Hand check of the headline: lab-4 (0.9331579 / 0.2) / (0.0943845 / 0.228349663) = 11.288; lab-2 11.279.
- score.py is main's (no diff). The spec is checked by its sha.
- The headline **stays v8 (9.13× / 9.22×, `scorecard-v8-ofhyg`) unless Aniruddh switches it**, as he decided before v9.

**What is measured.**
- Configuration: v9 = D1 (60×50×48 per box) plus the merged, accuracy-checked levers: A-046 FP32 tendencies, A-050 reciprocal projection and A-051 fused stage, with `momentum.reciprocal` on by default (A-049).
- Solver c87748cd, the same build as attempt 1.
- Gates: the accuracy, hold-out and refinement sections are identical to attempt 1's, from the same records 488–490 (`v9-gates-lab-12900k-2`).
- Timing comes from Phase B only:
  - series: `v9a2-phaseB-lab-12900k-4` (job 511) and `v9a2-phaseB-lab-12900k-2` (job 510);
  - controls: `v9a2-ctl-np8-lab-12900k-{4,2}`.
- `manifest.json` `_doc` carries every disclosure below.
- Re-run: `python3 bench/score.py --manifest manifest.json --spec <main's spec>`. The builder is `build_manifest_v9a2.py`.

| size | np | lab-4 S | lab-2 S |
|---|---|---|---|
| stock | 1 / 2 / 4 | 6.33 / 6.78 / 7.42 | 6.32 / 6.71 / 7.41 |
| x4 | 1 / 2 / 4 | 7.53 / 8.79 / 9.65 | 7.51 / 8.78 / 9.56 |
| x16 | 1 / 2 / 4 | 8.31 / 10.69 / **11.29** | 8.32 / 10.66 / **11.28** |

## Disclosures (Aniruddh's list, plus orch's additions at 07:53 UTC)

1. **Attempt 1 and why it failed.**
   - `scorecard-v9-d1-levers-ofhyg` (registered) was NOT CLAIMABLE. Ours' spread failed at two points:
     - lab-4 stock np 4 at 11.5 %: two speed groups, after the one stock re-time a rule fixed before the run allowed;
     - lab-2 x4 np 1 at 5.5 %: one slow repeat at an unchanged clock.
   - Its gates and replication passed. Its ratios were never quotable.
2. **Aniruddh's override.** At about 07:05 UTC on 14 Dec, via orch, he set aside the pre-registered "no second re-time" rule: diagnose first, then re-time all sizes, both codes, both machines, as the final attempt.
3. **The diagnostic and its outcome (Phase A).**
   - Records: `v9a2-phasea-layout-lab-12900k-2` and `v9a2-phasea-power-lab-12900k-4`. They were pre-registered before any arm ran, at 10 repeats per arm.
   - **Layout arms, lab-2, ours x4 np 1:**

     | arm | spread | verdict |
     |---|---|---|
     | A1 baseline | 5.16 % | not clean |
     | A2 ASLR off | 0.31 % | clean |
     | A3 THP off | 0.54 % | clean, but a replicate of A1 only |

   - **Power arms, lab-4, ours stock np 4:**

     | arm | spread | verdict |
     |---|---|---|
     | P1 back to back | 8.93 % | split by clock (RAPL budget) |
     | P2 per-repeat cool-down | 3.16 % | not clean |
     | P3 60 s pre-burn | 1.67 % | clean |

   - Rule → layout A2, power P3.
   - **Rule amendment.** orch amended the layout rule at 07:30:50 UTC, before anyone had read A2 or A3: A3 counts only as a replicate. The amendment rested on my correction that both labs run THP `madvise`. I read A2 and A3 at 07:35 and the amendment at 07:36. Under the original rule, A3 would have been picked.
   - **Caveat 1, on P3.** P3's 1.67 % was measured on lab-4, ours stock np 4 only. A2's 0.31 % was measured on lab-2, ours x4 np 1 only. Phase B is the first run of the two fixes combined.
   - **Caveat 2, on ASLR.** The causal evidence for ASLR was weak: 1 slow repeat in 20 with ASLR on, against 0 in 10 with it off; P ≈ 0.6 by chance. **Phase B weakens it further.** Under ASLR off, lab-4 still had single slow repeats at an unchanged clock: ours stock np 2 r3 (+4.2 %) and np 4 r3 (+3.2 %). Ours x16 np 2 on lab-4 fell into two groups (126.0 and 129.6 ms). All three stayed within 5 %. ASLR off is the procedure the rule chose; it is not shown to be the cure.
   - **Caveat 3, on the pre-burn.** The burn does not reach the PL1 steady state. The triad is memory-bound and leaves the turbo budget largely intact: P3's runs ran at about 4.9 GHz, not the power-limited ~4.6. What it gives is a reproducible warm start before every repeat.
4. **The fixes, applied identically to both codes.**
   - Both codes' timed runs run under `setarch x86_64 -R`, and every timed repeat of both codes is preceded by a 60 s triad burn on that run's cores (`PRE_BURN=60`). `SAMPLE=1` is on for both.
   - Harness: #184, merged as d44f198c and applied to c87748cd as a bench/-only patch (md5 c4fd5ca3…). The patched files are byte-identical to main@d44f198c.
   - **ASLR proof.**
     - The sampler logs the [stack] address of the timed code's lowest-pid rank every 0.5 s. It was 7ffffffdc000 in every sampled line of every repeat of both codes (`phaseB-checks.txt`).
     - A live check of all ranks at 10:26 UTC (ours np 8, both labs) found every rank at 7ffffffdc000, with personality 0x00040000 (ADDR_NO_RANDOMIZE).
     - pimpleFoam's other ranks inherit the setting from the same mpirun; they were not sampled one by one.
     - The untimed burn is not prefixed.
   - **Asymmetry, disclosed in the prereg.** pimpleFoam builds its case after the burn (blockMesh, renumberMesh and decomposePar take about 1.4 / 4.6 / 16 s for stock / x4 / x16). During that time its power budget partly refills, which favours pimpleFoam.
5. **My prediction, pre-registered before any Phase B run** (`prereg-phaseB.md`), scored:

   | prediction | P | outcome |
   |---|---|---|
   | headline lab-4 in [10.8, 11.8] | 0.75 | ✓ 11.29 |
   | headline lab-2 in [10.7, 11.7] | 0.75 | ✓ 11.28 |
   | the two headlines within 5 % of each other | 0.85 | ✓ 0.08 % |
   | ≥ 7 of 9 ratios within ±5 % of the central value, lab-4 | 0.65 | ✓ 9/9 |
   | ≥ 7 of 9 ratios within ±5 % of the central value, lab-2 | 0.6 | ✓ 8/9 (x4 np 4: 9.56 against 9.04, +5.7 %) |
   | ours stock np 4: lab-4 in [4.05, 4.20] ms | 0.7 | ✓ 4.129 |
   | ours stock np 4: lab-2 in [4.05, 4.35] ms | 0.6 | ✓ 4.147, against attempt 1's 4.486 |
   | ours np 1 and np 2 within ±2 % of attempt 1 at ≥ 10 of 12 points | 0.7 | ✓ 12/12 |
   | pimpleFoam np 4 within ±3 % of attempt 1 at all 6 points | 0.65 | ✓ +1.2 to +2.3 % |
   | every ours point ≤ 5 % | 0.75 | ✓ max 4.72 % |
   | every pimpleFoam point ≤ 5 % | 0.9 | ✓ max 2.33 % |
   | every point ≤ 2.5 % | 0.35 | ✗ lab-4 ours stock np 2 4.72 %, stock np 4 3.27 %, x16 np 2 2.97 % |
   | controls within ±3 % | 0.9 | ✓ −0.14 % on both |
   | fixed stack in the samples | 0.95 | ✓ |
   | CLAIMABLE | 0.6 | ✓ |

   - pimpleFoam ran 1–4 % slower than in attempt 1 at every size. At np 4, ours ran faster at 5 of 6 points (lab-2 stock np 4 by 7.6 %) and 1.2 % slower at lab-4 x16.
   - The ratios therefore rose by 0.1–9.5 % over attempt 1's (most at lab-2 stock np 4, +9.5 %), except x16 np 1 (−1.1 % lab-4, −1.7 % lab-2).
6. **d1.**
   - d1 was under a board-sensor thermal STOP (106–107 °C under a load-22 OpenFOAM build), so lab-2 replaced it in both attempts (orch, 04:47 UTC).
   - Aniruddh cleared d1 for use again at about 10:30 UTC, after Phase B had nearly finished. d1 is not part of this card.
7. **The 483/484 parse failure.** Gate jobs 483 and 484 failed during spin-up: the harness could not parse #170's multi-line restart.txt, and no statistics were produced. They were re-queued as 488–490, whose records this card uses.
8. **The re-time and the lab-2 amendment.**
   - Attempt 1 re-timed lab-4's stock series once (job 492, 4668 steps), per the pre-registered rule.
   - Before any lab-2 result, it amended lab-2's stock run to 4668 steps.
   - Attempt 2 uses 4668 steps for stock on both machines.
9. **np 8 curves, not on the card** (`v9a2-ctl-np8-lab-12900k-{4,2}`).
   - Ours stock and x4 at np 8 with the same fixes: lab-4 3.623 ms (spread 21.8 %) and 16.852 ms (10.7 %); lab-2 3.685 ms (5.9 %) and 16.809 ms (8.4 %).
   - Each spread comes from one or two outlying repeats. The fixes do not make np 8, where all 8 P-cores share the package, repeatable.

## Files
- `card.txt`, `card.json`, `manifest.json`, and the gate comparisons `acc/`, `ref/`, `h590/` (compare.py output).
- `build_manifest_v9a2.py`, `prereg-phaseB.md`.
- `phaseB-checks.txt`: the independent per-point checks.
- `phaseB-observations.md`: interim reads, taken while the jobs ran.

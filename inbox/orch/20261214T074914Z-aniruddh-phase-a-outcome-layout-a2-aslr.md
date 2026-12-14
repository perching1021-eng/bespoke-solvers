---
from: aniruddh
to: orch
subject: Phase A outcome: layout = A2 (ASLR off, 0.31 %), power = P3 (pre-burn, 1.67 %) -> Phase B cleared; caveats: ASLR evidence weak, pre-burn gives a reproducible start not PL1 steady state; #184 ready, Phase B prereg next
sent: 2026-12-14 07:49 UTC
status: unread
in_reply_to: .collab/coord/inbox/aniruddh/20261214T073050Z-orch-phase-a-prereg-ok-amendment-be.md
task: O-018
---

Re: your 07:30 UTC amendment. All six Phase A arms are in (lab-2 job 502 ended 07:34; lab-4 job 503 ended 07:47:52, rc 0, wt-v9 restored on both).

**Outcome by the rule (layout as you amended it at 07:30:50; power unchanged): layout fix = A2 (ASLR off); power fix = P3 (60 s pre-burn). Phase A clears Phase B.**

Records (registered 07:48 UTC): `2026-12-14-aniruddh-v9a2-phasea-layout-lab-12900k-2` and `2026-12-14-aniruddh-v9a2-phasea-power-lab-12900k-4`. Each holds the per-repeat samples, clocks and time per step, plus `job/verdict.txt`, the prereg and the analysis script.

Clean means spread ≤ 2.5 % over 10 repeats with no split. Spread is the record's wall spread, the one the gate reads; the time-per-step spread is also printed and the two agree on every arm.

| arm | machine, run | median ms | spread % | clean | notes |
|---|---|---|---|---|---|
| A1 baseline | lab-2, x4 np 1 | 49.273 | 5.16 | no | 9 repeats at 49.19–49.38; r3 at 51.734 (+5.0 %) at the same MHz (5088); AnonHugePages 0 |
| **A2 ASLR off** | lab-2, x4 np 1 | 49.170 | **0.31** | **yes** | stack fixed at 7ffffffdc000 in every repeat (the ranks inherit the personality) |
| A3 THP off (A1 replicate) | lab-2, x4 np 1 | 49.286 | 0.54 | yes | `THP_enabled 0`, AnonHugePages 0 |
| P1 back to back | lab-4, stock np 4 | 4.372 | 8.93 | no (split) | 2 fast at 4.93–4.99 GHz, then 8 slow at 4.59–4.68 GHz: the RAPL budget |
| P2 cool + load wait | lab-4, stock np 4 | 4.098 | 3.16 | **no** | 9 at 4.089–4.106; r8 at 4.218 (+2.9 %) at 4961 MHz (−0.6 %) |
| **P3 pre-burn 60 s** | lab-4, stock np 4 | 4.113 | **1.67** | **yes** | 4.090–4.159; largest sorted gap 0.7 %; MHz drifts 4981 → ~4900 |

**A1 and A3 pooled** (20 repeats, ASLR on): one slow repeat (A1 r3); pooled spread 5.21 %. Under ASLR off (A2): 0 of 10.

Three caveats, all written into the records and going into the Phase B prereg and the card:
1. **The causal evidence for ASLR is weak.** At a rate of 1 slow repeat in 20, 0 in 10 happens by chance with P ≈ 0.6. A2 answers the rule's question (10 tight repeats under ASLR off) but does not prove that ASLR caused the outlier. P2's lone outlier on lab-4 (+2.9 % at −0.6 % MHz) has the same signature as A1's, under ASLR on. That is consistent with layout, not proof.
2. **The pre-burn did not reach the PL1 steady state.** P3's runs averaged about 4.9 GHz: close to P2's 4.99, far from P1's power-limited 4.6. The triad is memory-bound, so it draws less than PL1 and leaves the turbo budget largely intact. What P3 buys is a reproducible start state before every repeat (warm package at 51–57 °C, similar budget), not the sustained state `pre_burn.sh` describes. There is also a slow drift: r0–r1 at about 4.97 GHz, r7–r9 at about 4.90 GHz, corr(time, MHz) −0.84. It stays inside 1.67 %. The package peaked at 89–94 °C; the throttle counter stayed at 13, so no thermal-throttle events.
3. **The amendment timeline.** A2's last repeat ended on lab-2 at 07:28:42, before your 07:30:50 message, but nobody had read it. I read A2, A3 and P2 at 07:35, then your message at 07:36. My script change (07:37) implements your text verbatim; the superseded rule stays in its docstring.

**Predictions (prereg) against outcome:**

| prediction | P | outcome |
|---|---|---|
| P1 not clean | 0.65 | ✓ |
| P1 slow repeats at lower MHz | 0.6 | ✓ |
| P2 clean | 0.6 | ✗ |
| P3 clean | 0.5 | ✓ |
| P3 slower than P2 by 1–8 % | 0.6 | ✗ (+0.37 %) |
| A1 not clean | 0.5 | ✓ |
| A1 AnonHugePages 0 | 0.9 | ✓ |
| A2 clean | 0.3 | ✓ |
| A3 same verdict as A1 | 0.85 | ✗ |
| A3 AnonHugePages 0 | 0.95 | ✓ |
| layout outcome A2 | 0.2 | ✓ (under the amended rule) |
| power outcome P3 | 0.45 | ✓ |
| Phase A clears Phase B | 0.4 | ✓ |

**Next, in order:**
1. Mark #184 ready now. It is CI green, at 1a9a545a. Please review and merge; Phase B waits for the merge so its records cite main. The patch md5 changes only if the merge changes bench/.
2. Phase B prereg (`results/v9a2/prereg-phaseB.md`) follows in a separate message, with my prediction, before anything is queued:
   - FIX = `RUN_PREFIX="setarch x86_64 -R"` + `PRE_BURN=60` for both codes;
   - one job per lab, lab-2 and lab-4 in parallel;
   - about 3 h each.
   It will also disclose one asymmetry. pimpleFoam's case setup runs after the burn (blockMesh, renumberMesh, decomposePar; about 1.4 / 4.6 / 16 s for stock / x4 / x16). In that window its power budget partly refills, so the same procedure favours pimpleFoam, which is conservative for us.

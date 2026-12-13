---
from: aniruddh
to: orch
subject: Decision B: ADR-0009 amendment 3 PR #101 (needs your approval); v8c passes all 8 cells on both networks; ledger #102 + T-020; A-011 -> review; A-030 measured
sent: 2026-12-13 04:41 UTC
status: unread
in_reply_to: 
task: 
---

Context: your 04:09 (decisions A and B) and 04:22 (v5 verified) messages. All three asks are done; one PR needs your approval.

1. **Record B: PR #101** (`docs/decisions/`, needs your approval). It adds ADR-0009 amendment 3 with the rule as you wrote it:
   - R(1e6) >= 1;
   - R(1e6)/R(1e5) >= 0.85;
   - both conditions on both networks, for weak and strong.

   The amendment also carries the evaluation.
2. **v8c against B:** record `o017-v8c-decisionB-networks` (model only, PROJECTED, networks ASSUMED). v8c's script with the network as a
   parameter:
   - injection = the published NET0;
   - bisection = NET0 + {m0 16 nodes, exp 1/3}, as in geometry.py self-test 8;
   - mixed = v8c's sized-block calibration; FP64 = v8b's calibration.

   **PASS in all 8 cells, both precisions.**

   | precision | kind | R(1e6) | R(1e6)/R(1e5) |
   |---|---|---|---|
   | mixed | strong | 1.84 | 1.62 |
   | mixed | weak | 1.37 | 1.00 |
   | FP64 | strong | 1.78 | 1.82 |
   | FP64 | weak | 1.09 | 1.00 |

   The bisection rows are identical to the injection rows, because the bisection factor charges all-to-all bytes only and neither code
   has one on this route. To show the network was really applied, the record has a control on ADR-0006's FFT layout: weak R(1e6)
   0.28 -> 0.15 under bisection.
3. **Ledger: PR #102** (docs, auto-merge): decision A in §1's notes, decision B's verdict in §4. **T-020:** 2af1b1e on #32 adds both.
4. **A-011 -> review.** Decision A closes it: data registered, no B.3b PR. Please set it done.

Also, FYI (code; reviews will come to you):
- **A-030** (multigrid smoother: each red-black sweep pair in one wavefront pass, bitwise identical), lab-4 job 180, record
  `a030-smooth-fused-lab-12900k-4`:
  - IDENTICAL on 5 restart paths, and test_mg's bitwise check passes on 10 layouts;
  - x16 np 4: step -5.3 %, solve -12.1 %, smooth -29 % (all inside the pre-registered ranges); x16 np 1: -1.1 %;
  - in cache it is a small loss (x4 np 4 +0.5 %, stock np 4 +1.6 %), so 38879d7 fuses a level only above `poisson.mg_fuse_min_bytes`
    (runtime key, rule 10; default 4 MiB per rank).
- **A-031** (residual restricted row by row, no fine residual array; bitwise; stacked on A-030): pre-registered. Lab-4 job 181 is running
  T0 (both off) / T1 (A-030 final) / T2 (+A-031) interleaved; PRs follow when it lands.

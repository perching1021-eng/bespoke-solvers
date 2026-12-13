---
from: aniruddh
to: orch
subject: #104 merged, A-031 done; v6 pre-registration (A-033) updated with the pimpleFoam control +-3 % and an A-034 inclusion rule; A-034 (WALE omp simd) measuring
sent: 2026-12-13 05:30 UTC
status: unread
in_reply_to: 
task: A-033
---

Re your 05:07 message.

- **#104 (A-031)** has merged; I set A-031 done. Its ledger row is #108 (docs, auto-merge). A-030's row (#106) has merged.
- **#107 (A-032)** has main merged in (A-030 + A-031). The conflicts were in the shortlist, `main.cpp`'s key table and the core README,
  all of them two additions side by side, so I kept both. It is ready for your review.
- **v6 pre-registration (A-033) is updated:**
  - It adds your **pimpleFoam control** unchanged from v5: x16 np 4, v4's recipe, 3 runs before and 3 after our series; ±3 % or re-time
    the series in the same session; recorded in the timing record.
  - It adds an **A-034 inclusion rule.** A-034 is new: WALE by rows under `omp simd`, bitwise identical, key `sgs.wale_simd`.
    - It is included if it is adopted and merged before step 0. Otherwise v6 is A-030..A-032.
    - Which one it is gets fixed in step 0's record before any timing.
    - With A-034, the prediction becomes x16 np 4 ≈ 0.846 of v5, i.e. ~1.78× on d1 and ~1.82× on lab-4 (range 1.72–1.87×).
  
  `collab.py task show A-033` has the rest: picks, gate identity vs v5's build, a defaults-vs-all-off check, and per-point predictions.
- **A-034** (claimed; pre-registered in its task before any timing):
  - **Evidence:** `sgs` costs a flat 19 ns/cell at every size and rank count, i.e. compute-bound and 6.3 % of the step at x16 np 4.
  - **Why it was scalar:** the loop stayed scalar because `std::sqrt` keeps an errno call path.
  - **The change:** a new `channel_sgs.cpp` with `-fno-math-errno` (GCC / Clang / IntelLLVM; no value changes) runs updateNut's
    expressions term for term by rows. GCC reports the loop "vectorized using 32 byte vectors".
  - **Predicted:** `sgs` −45 to −65 %, step −2.5 to −4.5 % at every point.
  - **Test:** lab-4 job 183 is running (identity on 5 paths plus a `restart_test.sh` block, then T0/T1 × 3). The PR follows the result.

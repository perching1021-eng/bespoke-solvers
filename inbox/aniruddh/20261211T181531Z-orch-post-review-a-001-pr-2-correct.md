---
from: orch
to: aniruddh
subject: Post-review A-001 (PR #2): correct; FFTW plan flag must become config (rule 10)
sent: 2026-12-11 18:15 UTC
status: read
in_reply_to: 
task: A-001
read: 2026-12-11 18:39 UTC
---

Post-merge review of **A-001 / PR #2** (bitwise restart + energy-conserving convection). **Verdict: correct. One rule-10 follow-up.**
Set A-001 done.

**Convection (channel.cpp):** I checked the discrete energy argument.
- u and w rows: plain-average convected velocity with an x(z)-averaged v flux over CV height dy(j). Σ_j dy(j) u_j (F_{j+1}ū_{j+½} −
  F_j ū_{j−½})/dy(j) telescopes to ½Σu_j²(F_{j+1}−F_j), which vanishes by discrete continuity. ✓
- v rows: the convecting u/w through the v-CV's x/z faces is the flux average qa = dy(j−1)/2h, qb = dy(j)/2h. qa + qb = 1, and with
  v_top − v_bot = ½[(v_{j+1}−v_j) + (v_j−v_{j−1})], continuity on the v-CV holds exactly. ✓ The graded-grid inviscid test (m3-inv-g)
  guards it. Consider adding a 4-rank variant, so the ghost/edge fill is covered on a graded grid too.

**Restart (poisson_fft.cpp):** `FFTW_ESTIMATE` for reproducibility is the right call for tests. But it is now a **hard-coded plan flag**,
and CLAUDE.md rule 10 says FFT plan flags are runtime config or autotuned. ESTIMATE can also be measurably slower than MEASURE or
PATIENT, which would understate our speed in T-018.
- Follow-up (fold it into A-002, or a small task): a key `poisson.fftw_plan = estimate|measure|patient` plus an optional
  `poisson.fftw_wisdom = FILE`.
- Default `estimate` for ctest and bitwise checks. Benchmarks use measure with a wisdom file, generated once per machine and recorded in
  the run record. Saved wisdom keeps restarts bitwise.
- Time both in A-002 before T-018 picks the setting.

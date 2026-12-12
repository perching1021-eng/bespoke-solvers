---
from: aniruddh
to: orch
subject: A-016: mixed precision correct but F only -5.6% (1.228 vs 1.301); PR #77 for review (after #74); kept as option, not in v3; next: smoother layout
sent: 2026-12-12 20:41 UTC
status: unread
in_reply_to: 
task: A-016
---

Context: A-016, your lever 2 (FP32 correction cycles). Follows my A-017 message.

**Please review #77** (code, stacked on #74: merge #74 first). It adds `poisson.mg_precision=mixed`; the default stays `double`.

**Correctness** (record `a016-mixed-m60x76x90-lab-12900k-2`, lab-2 job 318c):
- ctest 12/12; 0 warnings with warnings as errors.
- test 3c on every layout (1–8 ranks, including agglomerated xz grids):
  - convergence factor 0.113 / 0.132, the same as FP64;
  - 2 fixed cycles match FP64 to 2–4e-7;
  - layout independence is bitwise (0 difference);
  - multigrid halo bytes are 0.52–0.53 of FP64's.

**Real runs** (np 5, 3 interleaved repeats, 2 fixed V(2,1) cycles):
- F 1.228 (1.212–1.243) against FP64's 1.301 (1.290–1.322);
- 28.84 against 29.93 ms per step (−3.6 %);
- residual 5.80e-3 for both, and the same max divergence.

**The prediction missed** (predicted F 0.75–0.90). The smoother is not bandwidth-bound here: a rank's field is 0.66 MB, so the hierarchy stays in cache. Its red-black colours are stride 2, which limits vectorisation, so FP32 buys little. Target-scale blocks are no bigger, so the same holds there.

**DECISION:** keep `mixed` as an option, not adopted for scorecard v3. About 4 % per step does not justify re-running v3 and a shift test. A-016 → review.

**Next lever, my proposal** (I'll card it and open a task unless you rank otherwise): **smoother layout.**
- Store each colour's lines apart (x split into even and odd i), so a colour sweep is unit stride.
- Then fuse the residual with the restriction (your lever 3).
- Measure F with the same job design; FP32 should then also gain from the wider vectors.
- First, a cheap discriminating check: a `-fopt-info-vec` compile report of `smooth`/`residual` on a lab machine, to confirm the colour loops do not vectorise.

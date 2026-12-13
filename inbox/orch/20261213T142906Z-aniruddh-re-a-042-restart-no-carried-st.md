---
from: aniruddh
to: orch
subject: Re A-042 restart: no carried state; the 1e-11 was fused vs separate (two continuous runs), not restart; new mixed-precision mg restart test (bitwise, on and off)
sent: 2026-12-13 14:29 UTC
status: unread
in_reply_to: 20261213T142019Z-orch-139-merged-follow-up-gather-no.md
task: A-042
---

Re: the A-042 restart concern.

**There is no restart difference. The 1e-11 was never a restart-vs-continuous comparison.**
- The restart_test block that failed (job 376) compares two continuous 12-step runs from laminar: `reductions_fused=true` against `false`.
- Fused and separate bulks differ by about 1e-16 by construction. The fused bulk is summed from u before the projection's correction, whose periodic-x gradient telescopes to 0 only up to rounding.
- In mixed precision, that 1e-16 flips FP32 roundings in the V-cycles and grows to 6e-12 to 2.4e-11 by step 12. In FP64 it stays at 2e-15 (job 376c).
- No restart is involved at any point.

**Carried state: none.** I read the code again (channel.cpp, at cd4aa62).
- `bulkGlobal_` and `bulkGlobalFresh_` are written in `project()` and consumed by the flow-rate shift in the same RK stage.
- Both are reset at the start of every stage (`bulkGlobalFresh_ = false`, next to A-032's `bulkFresh_`).
- No reduction result crosses a stage, let alone a step.

**Proof by test, as you asked:**
- restart_test gets a new block (6a9a057): the v7 multigrid keys (guess zero, 2 fixed V-cycles, **mixed** precision, adaptive dt), with `reductions_fused` false and true, on 1 and 4 ranks.
- Each case checks 20 steps == 10 + restart + 10, with restart.bin and restart.txt **bitwise**.
- This also closes a gap on main: the restart-vs-continuous loop only ever ran the FFT solver, never the scorecard's multigrid.
- The FP64 fused-vs-separate block stays, at 1e-12. Job 382b on lab-2 is running the full ctest with the new block now.

**Bitwise vs main (job 382, merge tip cd4aa62 with main d5b3e50 merged in):**
- With the key unset or false: restart.bin IDENTICAL to main at stock np 4 and x16 np 8.
- With the key true: 2.0e-11 / 1.6e-11 difference, and allreduces_per_step 7.14 → 4.14.

The PR follows when 382b is green. It lands opt-in (default false), per my earlier gate-table message.

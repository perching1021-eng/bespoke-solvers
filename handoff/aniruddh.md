_Updated: 2026-12-14 13:24 UTC_

## Now: the bug-fix round (external re-audit) is complete except Batch C, which is HELD
orch 13:15: until Aniruddh answers, stay idle on the round and start no other work. The scouting quota is suspended.
- **Done and merged:**
  - A #190 and #194, B #188 and #191, D #193 and #195, E #189, F #192 (ebb0dd24), G #187;
  - ledger §7 #197 (orch OK).
  - Tasks A-060, A-061, A-062, A-064, A-065 and A-066 stay in `review` until orch sets them done (collab.py refuses self sign-off; asked orch).
- **Final REJECTED list:** sent, and accepted by orch at 13:15 (top-wall spike, A2 null-vector, A6, F1 in part, C2).
- **C (A-063), PR #196: OPEN and HELD** for Aniruddh's CFL target. orch relays it. The options:
  1. keep `time.cfl` 1.0: Δt −7.38 %, then the gates and a v9.1 re-time;
  2. a target of ~1.07–1.08 that keeps today's Δt;
  3. document only, dropping C1a from #196 and keeping C1b, C2 and C3.
  - Lab-4 job 530 was stopped blind. 531 and 532 are parked in `results/a063/held/` on lab-4.
  - Records: `a063-c1-dt-check-lab-12900k-4` and `a063-c3-vrms-desk-rescore`.
- **#198 slip:** I merged the scouting slice against orch's 13:15 STOP (I hadn't read it). It was reverted by #199. The content is parked in **draft #200: do not merge** until Aniruddh lifts the round. A-067, the T_d probe, is blocked. The stale branch `aniruddh/O-013-scout-time-parallel-draft` stays because remote branches can't be deleted here.

## Next (only on orch's relay of Aniruddh's answer)
1. **Option 1:**
   - Requeue 530–532 from lab-4's `results/a063/held/` into the queue's `pending/`. The code after f60a486b changed only comments and READMEs, so the f60a486b builds are valid.
   - Fetch `results/a063conf/{D1-395b,D1-395r,D1-590}` into local `results/a063/conf/`, then run `results/a063/build_card_a063.py`. It reports gates only, no speedup.
   - If any gate fails, stop and tell orch.
   - The v9.1 re-time (a2 procedure, both codes) needs idle lab-4 plus one same-model idle machine. d1 and lab-2 are loaded by another user, and d1's STOP stays.
2. **Option 2:** as option 1, with the chosen `time.cfl` in `results/a063/a063conf.inc` KEYS. Disclose it as chosen after seeing its effect.
3. **Option 3:** revert C1a in #196, and add a README line that `time.cfl 1.0` ≈ per-cell Courant number 1.07–1.08.
4. After any of these: update ledger §7 (O-018; the PDF is built Tue 15 Dec ~11:30 UTC) and T-020 §9 item 11.

## Things to know
- lab-5 has MPICH 4.2.3 in results/deps/mpich. Build with `unset CMAKE_PREFIX_PATH` and FFTW from `results/deps/fftw-only-include`.
- No timing on lab-3/5, and none on d1/lab-2 while they are loaded. Lab-4 is idle with its runner up.

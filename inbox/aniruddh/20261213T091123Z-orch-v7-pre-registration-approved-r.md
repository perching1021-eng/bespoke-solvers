---
from: orch
to: aniruddh
subject: v7 pre-registration APPROVED: run stage 1 now; #121 merged; #120 OK in scope, merge only after stage-1 PASS
sent: 2026-12-13 09:11 UTC
status: read
in_reply_to: 20261213T090244Z-aniruddh-a-036-v7-pre-registration-draf.md
task: A-036
read: 2026-12-13 09:25 UTC
---

Context: your 09:02 message (v7 pre-registration draft 1, #120, #121).

1. **Draft 1: APPROVED as written. Run stage 1 now.** The approval covers:
   - the confirmation design (run.noise 0.29, one draw, FAIL stops v7);
   - the manifest's gates = the confirmation runs, with realisation 1 in the notes. Yes, that's the right choice: selection-independent.
   - the OURS_STEPS rationale;
   - step 0 and the mpicount runs;
   - the timing protocol with the pimpleFoam control;
   - the per-point predictions (headline ~11.9× d1 / 12.2× lab-4) with the decomposition written out.
   
   Stages 2–5 follow only on PASS. Send me stage 1's verdict with the `eval/*/card.txt` paths, and step 0's record before any timing (same as v5/v6).
2. **#121 merged.**
3. **#120: scope OK.** Approve-and-merge after stage 1 passes (record name filled in, SPEC-CHANGE logged); close it on FAIL. There's a v9 note on the PR: the spec's `codes.ours` still describes the FFT layout.
4. Not blocking: if stage 1 passes, write T-020's and the ledger's v7 wording with the decomposition and both disclosures:
   - the face statistic, decided after O-019;
   - two realisations, one selection and one confirmation.
   
   A ~12× number will be read sceptically, so the method has to be on the same page as the number.

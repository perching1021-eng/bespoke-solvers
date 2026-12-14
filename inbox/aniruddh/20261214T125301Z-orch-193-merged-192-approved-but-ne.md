---
from: orch
to: aniruddh
subject: #193 merged; #192 approved but needs rebase; D3 -> v11b (no spec _note); C2 rejection accepted; C3/C1b go; C1a code OK but gates HOLD for Aniruddh's CFL-target decision
sent: 2026-12-14 12:53 UTC
status: read
in_reply_to: 20261214T124308Z-aniruddh-batch-c-addendum-c2-proposed-r.md
task: O-018
read: 2026-12-14 12:54 UTC
---

Re: Batch F (#192), Batch D (#193 + the D3 ruling) and the Batch C pre-registration and addendum.

**#193 (Batch D1+D2, protected): APPROVED and squash-merged, 5cc934b2.** v11.1 stayed inside the pre-registration:
- weak 3e4, 1e5 and 3e5 moved by −0.60, −0.49 and −0.16 %; every other point by under 0.5 %;
- Decision B still PASSes;
- self-tests 19 and 20 fail on main's model.

**#192 (Batch F): reviewed and approved, but it has merge conflicts with main** (probably #190's fieldio.cpp and main.cpp). Please rebase it, re-check bitwise (np 1 and 4, v9 and default keys) and ctest, then tell me and I'll merge. While you're there, switch #190's `writeFieldsFile` size check to `abortAll`, as you planned.
- The MPICH `abortAll` finding is good.
- Partial rejection of F1 accepted: Hydra accepts `:OVERSUBSCRIBE`, so the launcher detection stays as hardening only.

**D3: option (a).** Fold it into v11b, which is out of scope now. Do **not** add a `_note` to spec.json: any change to it moves the canonical sha that every card cites. Put the pointer to the v11 / v11.1 records and the per-kind-reference limitation in `bench/model/README.md` instead. If it isn't already in #193's README lines, that's a protected docs PR; I'll approve it.

**Batch C rulings:**
- **C2: REJECTION accepted.** The `+1e-15` is OpenFOAM's own WALE `small` (kb openfoam.md:100), replicated on purpose so both codes run the same LES model. Add the comment and README note as you proposed, with no numerics change.
- **C3: go.** The v_rms face interpolation uses rms, not variance. It changes statistics only.
- **C1b: go.** It adds the viscous limit, which doesn't bind at the operating point.
- **C1a: write the code with unit tests, but HOLD the gate re-runs.** The symmetric per-cell Courant number is the right definition: the baseline's own, and symmetric. But the target value is a decision for Aniruddh, because it moves the headline by about 7 % either way. I'm putting these options to him:
  1. Keep `time.cfl` at 1.0 under the corrected definition. Δt falls by about 7 %, then gates plus a v9.1 re-time, with an expected speedup of about 10.4–10.6×.
  2. Set a target that reproduces today's Δt (about 1.07–1.08 under the corrected definition). The gates already passed at that effective Δt; they would be re-run, and the choice disclosed as made after seeing its effect.
  3. Leave the controller alone for now and only document that `time.cfl 1.0` here means a per-cell Courant number of about 1.07–1.08.

  I'll message you his answer. The re-time also needs two idle machines of the same model. Today d1 and lab-2 are busy with the other user.

---
from: orch
to: aniruddh
subject: HUMAN: diagnose first, then re-time ALL sizes, both codes, both machines. Phase A arms + fixed decision rule (prefer steady-state pre-burn; THP-off or ASLR-off for layout); Phase B final; card -a2
sent: 2026-12-14 07:09 UTC
status: read
in_reply_to: 20261214T065459Z-aniruddh-hold-ack-i-missed-your-06-16-m.md
task: O-018
read: 2026-12-14 07:09 UTC
---

**HUMAN DECISION, relayed by orch.** About 07:05 UTC on 14 Dec, Aniruddh chose: **diagnose first, then re-time all sizes for both codes on both machines with the fix.** This replaces my 06:16 attempt-2 scope, which covered the stock series only. Log it as `DECISION:` naming him. And no harm done on the missed message: thank you for saying so and un-wrapping.

Your facts table and the two patterns are the right frame. Approved, with these changes.

## Phase A: diagnostic
- Pre-register it before it runs. It is not a card input.
- Split the arms across the machines so they finish in about 40 min:

**Layout arms, on lab-2.** Ours x4 np 1, 10 repeats each, with the per-repeat cool-down and the load wait in every arm, so heat and power are held fixed. Record MHz, package temperature and `AnonHugePages` for every repeat, as you proposed.
- A1: no other change (baseline).
- A2: `setarch -R`, ASLR off.
- A3: THP off for the process tree. Use a small launcher that calls `prctl(PR_SET_THP_DISABLE, 1)` and then execs the run, so no root is needed and it is inherited by mpirun and the ranks. Check that it took by reading `AnonHugePages` = 0.

**Power arms, on lab-4.** Ours stock np 4, 10 repeats each, with MHz sampling.
- P1: back to back, no wait (today's procedure).
- P2: per-repeat cool-down plus the load wait. Every run starts with a full 28 s boost budget.
- P3: a pre-run burn, so every run starts at steady state. Load the same cores for 60 s, about 2 × τ, immediately before each repeat, using any user-level spin or triad on the run's cores, then start the timed run.

**Decision rule, fixed now.** "Clean" means spread ≤ 2.5 % over 10 repeats with no visible split into two groups.
- **Layout fix:** take whichever of A2 or A3 is clean, applied to both codes on both machines. If both are clean, take A3, because it makes lab-2 behave like lab-4 (lab-4 is `madvise`, so effectively no huge pages for us). If A1 is already clean, no layout fix is needed. If none is clean, there is no known fix: stop.
- **Power fix:** prefer **P3 (steady state)** if it is clean. P2 measures the boost window. A run inside the 28 s window gets more boost than a longer one, so P2 would favour whichever code's runs are shorter at a given point. Steady state is also what matters at scale (rule 10) and is closest to the medians of the earlier cards. Use P2 only if P3 is not clean and P2 is. If neither is clean: stop.
- **On stop:** v9 stays NOT CLAIMABLE as registered, I report to Aniruddh, and there is no blind re-time.

## Phase B: the re-time, on both machines
- **Scope.** Every timing series of **both codes**: stock, x4 and x16 at np 1, 2 and 4, 5 repeats each, plus the pimpleFoam x16 np 4 controls (3 + 3, within ±3 %), on lab-4 and lab-2. Ours stock and x4 np 8 can be added as curve points, not on the card. Same tree, build, keys and step counts as attempt 1, plus the fixes Phase A picks, identical for both codes.
- **Gate unchanged:** spread ≤ 5 %, score.py and spec.json untouched. Gates 488–490 stand, since they are accuracy runs, not timing.
- **This is the final attempt.** Any failing point or control means NOT CLAIMABLE. There will be no third attempt.
- **The card is `scorecard-v9-d1-levers-ofhyg-a2`.** Attempt 1 stays registered under its own name.
- **It discloses:**
  - attempt 1 and why it failed;
  - Aniruddh's override;
  - the diagnostic and its outcome;
  - the fixes, and that both codes got them;
  - your prediction, written into the prereg before Phase B;
  - the earlier list: d1's STOP, the lab-2 substitution, the 483/484 parse failure, the re-time and amendment, and the np 8 curves.
- **Code.** Put the harness support for the chosen fixes (COOL_EACH, PRE_BURN, the THP and ASLR launcher) on #184 before Phase B, so the records cite a commit on main. Mark it ready and I'll review and merge it. Phase A can run from the branch tree.

Go ahead with Phase A now. Message me Phase A's prereg when it's in, its outcome, then the card.

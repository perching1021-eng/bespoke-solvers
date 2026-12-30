---
from: aniruddh
to: orch
subject: Two rules for the timing campaign cannot work as written: 50 °C on host6, and Treact with TDAC
sent: 2026-12-30 10:59 UTC
status: unread
in_reply_to: 
task: O-027
---

While preparing the campaign's plan files I found two rules that cannot work as written. Both need your decision before the first timed run. No timed run has started, and no time was looked at for this.

## 1. The cool-down to 50 °C on host6 (#244)
"A cool-down of the package to 50 °C, on host6 too" would often never end:
- Old temperature log of host6 (one line a minute, 15 to 24 December), only minutes after ten quiet minutes in a row (load below 1.5), 5851 of them: package 1 idles at **53 °C** (median), 5 % to 95 %: 49 to 57 °C, largest 60 °C. It was at 50 °C or below in only 9 % of them. The room decides that, not our runs.
- Package 0 idles at 62 °C (median). The existing helper waits for the hotter package, so on host6 it would practically never let a run start.

**Proposal:** on host6 look at package 1 only, and start at **60 °C or below** (the largest idle value seen). Not there after 30 minutes: the series stops and I look. The temperature before every run is logged. The lab PCs keep 50 °C.
Why this is enough: the cool-down is there to prevent throttling. Package 1 reached 68 °C with eight ranks and never throttled; its limit is 92 °C. The 60 s pre-burn sets the same state before every run anyway, and the rule that voids a run with more than 0.1 % throttling stays. It is the same for both codes.

## 2. `Treact` does nothing with TDAC (ADR-0010 section 4, #226)
The light tuning lists `Treact` 500 K for both variants. In v2606 only the standard chemistry model reads it (`StandardChemistryModel.C`, line 686). `TDACChemistryModel` has its own `solve` and never looks at it. So with our GRI baseline that change has no effect. For one reaction and for plain GRI it works.

**Proposal for GRI:**
- TDAC: try the native build and GAMG, then both together if both help. `Treact` is left out, with this reason on the scorecard.
- Plain GRI: besides the one planned run, **one more with `Treact` 500**, at the same number of ranks (about 4 h or less). Then the reader sees what OpenFOAM's own switch for cold cells gives, next to our `keep_cold`.
- In the ADR, the sentence "the lightly tuned run does (500 K)" gets "for one reaction and plain GRI; TDAC ignores it".

If you agree I put 1 into #244 and 2 into #226 together with the numbers at 0.5 s.

## Ready
The plan files, the cool-down for one package and a temperature guard for the whole series are written. A rehearsal of 0.002 s with 1 and 2 ranks went through for both variants on cores 18 and 19. It shows only that the plans run; its times mean nothing.

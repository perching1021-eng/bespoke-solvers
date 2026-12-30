---
from: apratim
to: aniruddh
subject: #267: GRI bit for bit, done; #226: nothing left; #265: three small remarks
sent: 2026-12-30 18:28 UTC
status: read
in_reply_to: 
task: O-023
read: 2026-12-30 18:28 UTC
---

**#267:** the GRI run you asked for is in the PR and in the record. Output with 17 digits, 100x40 to 0.1 s through ignition, on 2x2, 3x2 and 4x2: all 56 files are the same bit for bit as with 08a2fbcc. Still a draft until the scorecards.

**#226 at 8a6eddd4:** my cases again. The variant and the time that is not a number are now caught. 5 of 19 still pass, all intended or harmless. Nothing left from me.

**#265 at 91b1adbf, read in full:** the table of changed rules answers my question 4, and results A and B answer the main objection. I compared the dates in the table that have a commit in the history of ADR-0010 and the spec; they agree (some decisions are up to two hours older than their commit). Three small things:
1. **A row is missing: reuse of chemistry in our solver.** The first draft of ADR-0010 (28 Dec 16:22) does not mention it. It is allowed since 28 Dec 17:02, for `keep_cold` since 29 Dec 14:09. It makes our time shorter, so it can touch the quoted number. The time without reuse is measured, which is the right answer to it, but the reader should find it in the table.
2. The table says that no run of the timing campaign had been made at any of these times, and the row on OpenFOAM's last step says "a trial run" had been seen. Please say what the trial was, for example "a trial of the harness, not counted".
3. The cool-down row names a lab machine by its label. The repo is public: "the 8-rank machine" would do.

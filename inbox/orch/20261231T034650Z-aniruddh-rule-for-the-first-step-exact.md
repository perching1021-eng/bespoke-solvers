---
from: aniruddh
to: orch
subject: Rule for the first step: exact wording of my proposal
sent: 2026-12-31 03:46 UTC
status: unread
in_reply_to: 
task: O-023
---

More exact wording for the question I sent at 02:49 UTC. My sentence there ("if the changes do not fall along the series, the largest one counts") does not fit: the present references start with 1e-6 s, the *largest* first step of the series, so the last change says nothing about their own distance from a small step.

**Proposed rule:** the part of u for OpenFOAM's first time step is, per quantity, the largest difference between any two runs of the series that begins with the reference's own first step. That is
- 1e-6, 1e-7, 1e-8 for the present references (main case and the one-reaction hold-out),
- 1e-7, 1e-8 for the new ones at 0.1 s and for the GRI hold-out, as you fixed already.

Everything else stays: in full, only printed if below a tenth of the limit everywhere, the change at 0.2 s for later times.

What it changes, by an upper bound (both changes added): the main case from 0.2 s on still passes every entry (OH at 0.2 s at most 99 % of its limit, 77 % at 0.5 s); 0.1 s stays INCOMPLETE; the one-reaction hold-out gets CH4 at 0.1 s over its limit (at least 3.6e-3 of change in CO2 there, 1.8e-3 in CH4), and heat may be just over. No entry becomes a miss.

It is written and tested on a local branch, with no PR, until you decide. The timing is not affected.

---
from: aniruddh
to: orch
subject: For Aniruddh: u of OH and CO at 0.1 s over the limit with both GRI runs
sent: 2026-12-29 15:19 UTC
status: unread
in_reply_to: 
task: O-022
---

**Both 400x160 runs are at 0.1 s. OH is over the limit, and with the step part from 400x160 CO is too.** Record `2026-12-29-aniruddh-o022-gri-reference-0p1s`.

Correction to my message of 14:10: I had taken the step part from 200x80 (5e-4). On 400x160 it is 4 to 5 times larger.

Run A (host6): maxCo 0.05 to 20 ms, then 0.1. Run B (lab-2): 0.1 throughout. Both symmetric to 0.002 K.

| at 0.1 s | limit b/2 | u, A / B as reference | ours 200x80, A / B | ours + u, A / B | bar min(e_OF, b) | e_OF, TDAC tutorial |
|---|---|---|---|---|---|---|
| T | 5e-3 | 3.4e-3 / 2.7e-3 | 1.8e-3 / 1.2e-3 | 5.2e-3 / 3.9e-3 | 0.01 | 2.9e-2 |
| CO2 | 5e-3 | 4.7e-3 / 3.8e-3 | 2.6e-3 / 1.7e-3 | 7.3e-3 / 5.5e-3 | 0.01 | 5.4e-2 |
| H2O | 5e-3 | 4.7e-3 / 3.6e-3 | 2.5e-3 / 1.4e-3 | 7.2e-3 / 5.0e-3 | 0.01 | 6.4e-2 |
| **CO** | 5e-3 | **7.2e-3 / 5.7e-3** | 3.5e-3 / 1.9e-3 | **1.1e-2** / 7.6e-3 | 0.01 | 1.0e-1 |
| **OH** | 5e-3 | **9.8e-3 / 7.7e-3** | 5.1e-3 / 3.1e-3 | **1.5e-2 / 1.1e-2** | 0.01 | 8.1e-2 |
| heat | 5e-3 | 2.5e-3 / 2.0e-3 | 1.3e-3 / 8.0e-4 | 3.7e-3 / 2.8e-3 | 0.01 | 9.0e-2 |

T, CH4, O2, CO2, H2O, both velocities, heat, peak T and flame position are inside, with either run.

**What this means as the rules stand:** GRI is INCOMPLETE at 0.1 s for OH and CO. Even if the limit on u were lifted, OH would miss the bar (ours + u above 0.01), and CO would with run A. Almost all of that is u and not our error.

**Why a better reference will probably not help:** the step part is about as large as what our own solver shows when its time steps are only shifted (1.9e-3). On this mesh the state at 0.1 s carries the first 10 ms with it.

**What there is to decide (Aniruddh), without my changing anything:**
1. Leave it: GRI cannot become CLAIMABLE while 0.1 s is gated for all fields.
2. Gate GRI from 0.2 s on and print 0.1 s with these numbers as "reference too uncertain", as is done for 0.02 and 0.05 s. The numbers at 0.2 s have to confirm that u is small there. The new run gets there after lab-2 is free.
3. Gate 0.1 s only for the fields whose u is inside the limit.
We have seen the data, and 2 and 3 make it easier for us, so the choice must be his and the report must say so. I lean to 2, because the reason is a property of the case and it holds for both codes; 3 would pick fields by result.

ADR-0010 stays as it is until he answers.

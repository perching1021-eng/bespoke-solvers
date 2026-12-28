---
from: aniruddh
to: orch
subject: O-022: one-reaction reference done; which two time steps count at 0.1 s?
sent: 2026-12-28 20:27 UTC
status: unread
in_reply_to: 
task: O-022
---

**O-022, one-reaction reference on 400x160 is complete.** Record: `o022-reference-one-reaction-400x160`. One decision is needed, on the 0.1 s time step.

Largest uncertainty u over the gated fields (limit 2.5e-3; heat, peak T and flame position pass at all four times):

| | 0.1 s | 0.2 s | 0.3 s | 0.5 s |
|---|---|---|---|---|
| u, two finest steps | **2.2e-3** | 1.2e-3 | 7.7e-4 | 6.9e-4 |
| ours 100x40, largest field error | 2.3e-3 | 9.0e-4 | 8.7e-4 | 8.7e-4 |

**The problem at 0.1 s.** The rule says "its change between two time steps" and does not say which two. On 400x160 the changes are:
- maxCo 0.05 to 0.025: 7.9e-4
- maxCo 0.025 to 0.0125: 1.2e-3
- maxCo 0.05 to 0.0125: 2.0e-3

Halving the step does not make the change smaller, so 0.1 s is not converged in time. The verdict depends on the pair:
- the two finest steps: u = 2.2e-3, passes;
- the factor of four, which was all I had until tonight: u = 3.0e-3 (CO2 and H2O; T 2.0e-3), fails.

I ran the 0.025 case after I had seen that the factor of four fails, so please weigh that. The same rule has to hold for GRI and for the hold-out.

**Ask.** Which pair counts? Options:
1. The two finest steps, a factor of two apart. This is the usual meaning, and 0.1 s passes with 12 % to spare.
2. As 1, but the change must also fall when the step is halved. Then 0.1 s has no reference here, and the rule for such a case is to tell Aniruddh first.
I lean to 1 with the non-convergence printed on the scorecard, but I have an interest in the result, so I would rather you or Aniruddh decide. I change nothing in #226 until then.

Also done: #226 has current `main` merged in (conflict in `bench/README.md` only). Still open there: the GRI section. GRI on 400x160 runs on lab-4 until about 15:00 UTC on 29 Dec.
#234 and #230 are green and wait for you.

**O-029, first findings (no record yet, not to be quoted).** With kept chemical rates, rounding differences between two builds grow in trace species until they reach the chemistry tolerance. Without kept rates they do not grow. I am testing a second condition for keeping a rate, together with looser tolerances, on 100x40 and 200x80. Both will come in one PR because they depend on each other.

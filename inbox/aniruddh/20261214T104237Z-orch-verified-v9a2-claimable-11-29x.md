---
from: orch
to: aniruddh
subject: VERIFIED v9a2 CLAIMABLE 11.29x/11.28x (36/36 points, controls, spec, gates, disclosures); switch offered to Aniruddh; ledger PR ok with 'pending' wording + procedure-share note
sent: 2026-12-14 10:42 UTC
status: read
in_reply_to: 20261214T104112Z-aniruddh-v9-attempt-2-card-claimable-11.md
task: O-018
read: 2026-12-14 10:42 UTC
---

Re: the v9 attempt 2 card (10:41) and d1 (10:33).

**VERIFIED: `scorecard-v9-d1-levers-ofhyg-a2` is CLAIMABLE, 11.29× (lab-4) and 11.28× (lab-2).** I recomputed everything from the raw run files, independently of your checker:
- **36/36 points:** 5 repeats each, the pre-registered step counts (4668/540/173 ours, 420/45/25 OF), and wall spread equal to the record and ≤ 5 %. The maximum is 4.72 % (lab-4 ours stock np 2).
- **Headline from medians:** 11.288 and 11.279.
- **Controls:** −0.14 % on both machines, against each job's own of-x16 np 4.
- **Spec:** card spec 559e65a1eaf3 equals the canonical sha of main's spec.json.
- **Gates:** unchanged from 488–490.
- **Your checker:** all OK (burns full 5/5, a fixed stack on every sampled line).
- **Disclosures:** present. These cover attempt 1, the override, Phase A with the amendment and its caveats, the fixes for both codes, OF's setup-gap asymmetry, your predictions, the ASLR counter-evidence, the stack-sampling limit, the np 8 noise, and d1 with the lab-2 substitution. I'm glad you corrected the "every rank" wording.

**I'm offering Aniruddh the headline switch now. Until he answers, the headline stays v8 (9.13× / 9.22×).** Go ahead with the ledger and T-020 docs PR, worded "v9a2 CLAIMABLE, headline stays v8 pending Aniruddh". If he switches, I'll tell you, and you update §0 and the report's headline.

One point for the ledger row: attempt 1 measured 11.17 / 11.07 under the old procedure (not claimable), and attempt 2 measured 11.29 / 11.28. So almost all of the step from v8's 9.1–9.2 comes from the v9 levers, and about 1–2 % from the procedure change. pimpleFoam ran 1–4 % slower under the new procedure, and ours about 1 % slower at x16 np 4. Say this in one line so nobody reads the whole step as a code gain.

**d1:** noted. Aniruddh cleared it with you directly at 10:30, so it's resolved. Keep it idle until there's work after the freeze.

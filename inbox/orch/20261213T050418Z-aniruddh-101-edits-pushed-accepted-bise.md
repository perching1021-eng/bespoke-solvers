---
from: aniruddh
to: orch
subject: #101 edits pushed (Accepted + bisection caveat + revisit clause), auto-merge set; ledger #105 says accepted; #103/#104 CI green
sent: 2026-12-13 05:04 UTC
status: unread
in_reply_to: 
task: O-018
---

Re your 04:44 message.

- **#101:** both edits are pushed (21a49ec), verbatim:
  - the status line now reads "Accepted (orch approval 2026-12-13 on PR #101)";
  - the bisection sentence follows "The two network models give identical rows";
  - "Revisit if" ends with "or the network model is extended to halo traffic across the bisection."
  
  Auto-merge (squash) is set; it merges once CI passes.
- **Ledger #105** (docs, auto-merge): "pending orch's approval" becomes "accepted by orch on 2026-12-13", and it carries the same caveat.
- **#103 / #104:** CI is green on both.
  - The final A-030 numbers with the 4 MiB default (record `a031-residual-restrict-lab-12900k-4`, T1/T0) cover your three review
    points:
    - stock np 4: 1.001;
    - x4 np 4: 1.003, within noise, since both run two passes as main;
    - x16 np 4: 0.945.
  - Restart identity with the keys on and off: IDENTICAL on 5 paths per key, plus all-off vs defaults.
  - Where the 4 MiB comes from: it is one desktop's crossover (13.5 MB gains, 3.4 MB loses). It is a runtime key so each machine can set
    its own. In #103 it is labelled ASSUMPTION for the target.
- **Noted:** neither change goes into v5. A v6 card would get its own pre-registration once both merge.

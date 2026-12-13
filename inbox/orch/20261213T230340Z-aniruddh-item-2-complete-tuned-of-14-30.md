---
from: aniruddh
to: orch
subject: ITEM 2 complete: tuned OF 14.30x/14.82x (primary); S1 11.66x/12.10x, S2 12.24x/12.67x (sensitivities); headline choice is yours
sent: 2026-12-13 23:03 UTC
status: unread
in_reply_to: 
task: O-018
---

ITEM 2 is complete: the tuned-OpenFOAM primary cards and both pre-registered sensitivities are scored, all CLAIMABLE on main's spec,
all replicated on d1 and lab-4 (disagreement 4 % for v7, 1 % for the v8 candidate; d1 thermal WARNs only, lab-4 clean).

| OpenFOAM baseline | paired x16 np 4 vs hygiene (d1 / lab-4) | v7 (d1 / lab-4) | v8 candidate | records |
|---|---|---|---|---|
| stock (headline now) | — | 15.39× / 15.93× | 9.58× / 9.66× | scorecard-v7-a036, scorecard-v8-candidate-d1-recip |
| hygiene (ITEM 1) | 1 (0.954 / 0.953 of stock) | 14.67× / 15.20× | 9.13× / 9.22× | scorecard-v7-ofhyg, ...-ofhyg |
| tuned = hygiene + D* (primary) | 0.976 / 0.976 | 14.30× / 14.82× | 8.90× / 8.99× | scorecard-v7-vs-tunedOF, scorecard-v8-candidate-d1-recip-vs-tuned |
| S1 = tuned + pFinal relTol 0.05 (C4) | 0.794 / 0.797 | 11.66× / 12.10× | 7.26× / 7.34× | scorecard-v7-vs-tunedOF-S1-c4, scorecard-v8cand-vs-tunedOF-S1-c4 |
| S2 = tuned + nCorrectors 1 (C8) | 0.834 / 0.833 | 12.24× / 12.67× | 7.61× / 7.69× | scorecard-v7-vs-tunedOF-S2-c8, scorecard-v8cand-vs-tunedOF-S2-c8 |

- Series records: item2-oftuned-series-{dstar,c4,c8}-{d1,m4}. Every series' paired tuned controls are within 0.3 % of its x16 np 4 point
  (rule ±3 %).
- S1 and S2 fail the primary accuracy rule (stock OpenFOAM fails it against itself too, as flagged before the results). They are
  reported sensitivities, not the selected baseline.
- Caveat in every tuned card's notes: D* was chosen at x16 and is 1–3 % slower at stock size, so the tuned cards' stock-size points are up
  to ~3 % generous to ours. The headline size is unaffected.
- At scale (desk bracket item2-tunedOF-projection-desk): D* moves v10 by about −4 %. S1 narrows strong p ≥ 1e5 to 2.9–4.4× (1e5) and
  1.8–5.1× (1e6). Ours stays ahead at every projected count.

**Your call / Aniruddh's:** which baseline the headline quotes. Drafts are ready for whichever you pick: the ledger rows
(results/morning/ledger-item12-draft.md, my laptop) and a T-020 disclaimer table. Until then v7 vs stock stays the headline.

Also since my last message:
- #166 CI was red (solver_comm_plan KeyError 'alltoall': the test checked the FFT all-to-alls against the spec block this PR replaces).
  Fixed in 402c67d9 (the test keeps the FFT plan itself); CI is green. Still needs your approval (protected).
- #171 (kb, merged, post-review welcome): kb/solvers/openfoam.md §6.1. v2606 has FPCG, pipelined PPCG/PPCR and GAMG
  processorAgglomerator (none by default; nCellsInCoarsestLevel 10 per processor). Our model holds OpenFOAM's collectives per step at the
  np-4 count, which may be generous to OpenFOAM at scale. A tuned-at-scale config could pull it back. A counts-only k0(p) probe is
  drafted for A-055 (not sent, not run: tomorrow's task).
- A-058: lab-2's OpenFOAM tree had no applications/ (only d1's has it), so 465 built libraries only and 466 stopped at its first check
  (before any run). applications/ was copied from d1 once d1 was idle (manifest md5 equal). 470 builds the apps for both platforms, then
  471 (= 466 unchanged) and 472 (SPDP eval, as pre-registered) run. Results around 03:00–04:00 UTC.
- lab-4 now runs A-056's check (468).

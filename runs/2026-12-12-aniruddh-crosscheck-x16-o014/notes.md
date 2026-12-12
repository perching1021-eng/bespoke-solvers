# Run: crosscheck-x16-o014 (build cross-check, ADR-0007 C.6 amendment; reported, not a gate)

**Question:** Does the lab desktop reproduce the laptop's x16 speedup with the T-018 recipe (40×50×60 per box), catching a build or machine artefact?

**Setup:** `bench/score.py` (main 647a824) on a perf-only manifest (`build_manifest.py` in this record): x16 records of both codes on
`aniruddh-laptop` (2026-12-11; ours built from 258cdc3ca7-dirty, stated as-is) and `aniruddh-lab-12900k` (pimpleFoam job 130,
ours job 135 = `perf-ours-x16-aniruddh-lab-12900k`, main 434e608). dt ours 0.270940837 (the 40×50×60 accuracy run `t017-z2-w24`), pimpleFoam 0.2.
The other gates print INCOMPLETE by design; only the per-machine and replication lines are quoted.

**Result:** speedup at x16, np 1 / 2 / 4: laptop 4.75 / 5.93 / 6.95×, desktop 4.70 / 5.97 / 7.41×.
Headline line: `aniruddh-laptop: 6.95x, aniruddh-lab-12900k: 7.41x`; replication line: `PASS (2 machines, disagreement 6%, limit 25%)`.

**Conclusion:** The two machines agree within 1 % at np 1–2 and 6 % at np 4: no build or machine artefact. Both are Alder Lake,
so this says nothing about a cluster. These are 40×50×60 numbers, not the scorecard's (60×76×90): context only, not a claim.

**Next:** T-020 reports it next to the scorecard v2 headline.

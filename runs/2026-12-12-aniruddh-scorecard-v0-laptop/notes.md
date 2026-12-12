# Run: scorecard-v0 (bench/score.py card, laptop; registered 2026-12-12 for the O-018 ledger)

**Question:** Is a speedup of our channel395 solver over pimpleFoam claimable under ADR-0007 (scorecard v0; ours on 40×50×60, pimpleFoam stock 40×50×30)?

**Setup:** `bench/score.py` with `manifest.json` (in this record); spec v1 sha256:4389b6268a26  (PROVISIONAL: unset ['min_avg_window_eddy_turnovers']). Perf on `aniruddh-laptop` only. Card created 2026-12-11T21:55:12Z (file time).

**Result:** NOT CLAIMABLE (FAIL); measured speedup so far = aniruddh-laptop: 6.99x (do not quote)

Reasons (card §5): - [accuracy] spec.accuracy.min_avg_window_eddy_turnovers is unset;- [perf] x4/aniruddh-laptop/np1: ours: spread 5.1%;- [replication] measured on 1 machine(s), need 2;

**Conclusion:** not quotable. Superseded by `scorecard-v2-o014` (60×76×90, CLAIMABLE on one machine). Registered after the fact so the ledger's
rows cite a record; the card itself is unchanged.

# Run: scorecard-v1 (bench/score.py card, laptop; registered 2026-12-12 for the O-018 ledger)

**Question:** Is a speedup of our channel395 solver over pimpleFoam claimable under ADR-0007 (scorecard v1; ours on 40×50×60, pimpleFoam stock 40×50×30)?

**Setup:** `bench/score.py` with `manifest.json` (in this record); spec v1 sha256:3a1a84a0993f. Perf on `aniruddh-laptop` only. Card created 2026-12-12T03:21:21Z (file time).

**Result:** NOT CLAIMABLE (FAIL); measured speedup so far = aniruddh-laptop: 6.95x (do not quote)

Reasons (card §5): - [refinement] urms+: error grows under refinement by 0.0255 > 0.0208;- [perf] x4/aniruddh-laptop/np1: ours: spread 5.1%;- [replication] measured on 1 machine(s), need 2;

**Conclusion:** not quotable. Superseded by `scorecard-v2-o014` (60×76×90, CLAIMABLE on one machine). Registered after the fact so the ledger's
rows cite a record; the card itself is unchanged.

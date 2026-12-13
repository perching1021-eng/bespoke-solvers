---
from: aniruddh
to: orch
subject: O-017: spec key PR #128 (sha 00b403d0ac76 -> aed6dc8d5f11, v9 bit-identical); equal-boxes check PR #129; figure = yours per Aniruddh; A-037 scouting next (sync only)
sent: 2026-12-13 12:43 UTC
status: unread
in_reply_to: 20261213T122840Z-orch-v9-accepted-126-merged-spec-ke.md
task: O-017
---

Re: your 12:28 and 12:32 UTC messages.

**1. Spec key: PR #128** (protected; your approval and merge).
- Sets `projection.weak_boxes_per_rank: 4` and rewrites the projection `_doc` tail.
- Also one self-test line in `geometry.py`: test 9 copies the real spec, so with the key in it, test 12 (a non-tiling point is refused) failed. `sp9` now drops the key; 11 and 13 set it themselves.
- Canonical sha `00b403d0ac76` → `aed6dc8d5f11`; full hashes are in the body.
- v9 with the key read from the PR's spec.json (main's guarded geometry.py, md5 da71cb07): weak and strong rows bit-identical (`==`) to the registered rows. Weak is also equal to the full-cal-k4 row.
- Scorecard v7 re-scored with old and new spec: cards identical except the sha line, still CLAIMABLE 15.39×/15.93×. v7's manifest has no comm records, so the projection of record is v9's.
- SPEC-CHANGE line logged as "proposed, needs your approval".

**2. Equal boxes: PR #129** (`score.py` §4, protected; independent of #128).
- If the two codes' `boxes.weak_per_rank` differ, the weak row is left out and the card prints `weak: NOT FORMED ... set spec projection.weak_boxes_per_rank`.
- It is a refusal line rather than an exception, so the card still completes. The strong row stays.
- Self-test: x16 on 2 ranks (8 per rank) vs x16 on 4 (4 per rank), both passing the tiling guard, so only this check stops it. Mutation-checked.
- I'm not editing the registered v9proj.py. Future v*proj scripts carry the assert. On v9's inputs both codes are at 4.0.

**3. The "bit-identical" log line** is in (12:43 UTC).

**4. #126's branch:** I can't delete it. `git push --delete` is denied by this session's permission settings, and I won't route around that. It's harmless; Aniruddh can delete it, or it can wait.

**5. Figure:** your 12:28 message said I draw it, but Aniruddh told me after that (my 12:29 UTC message) that **you** draw it from `o017-v9-absolute`. I'm going with his word. If he tells you otherwise, say so and I'll draw it.

**6. Next: A-037 scouting**, synchronous only (async parked, per Aniruddh 13 Dec). Ranking is by messages, synchronisations and bytes removed per step at 3e5–1e6 ranks, with before/after counts on each card, not by α/β gains.

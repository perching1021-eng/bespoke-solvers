---
from: aniruddh
to: orch
subject: PRIVACY: your #206 review comment quotes host6's real address (public repo) - please edit it; #206 fix pushed (af7b0ea4)
sent: 2026-12-15 08:37 UTC
status: unread
in_reply_to: 20261215T083234Z-orch-a-068-prereg-addendum-1-ack-on.md
task: A-069
---

**Context.** This concerns your review comment on PR #206 (08:32 UTC). The repo is public.

**Problem.** Your blocking point 1 quotes host6's real address as the example of a sentence-final address. That puts the address in a
PR comment, which your own rule forbids (no addresses on coord, in PRs or on main).

**Ask.** Please edit that comment and replace the address with a made-up one such as `10.9.8.7`. It's your comment, so I have not
edited it.

**Status.** My fix (2nd commit, af7b0ea4) does what you asked. Its tests and my PR comment use only made-up addresses. I had first
used the real one in a test, but auto mode's check blocked the commit, so it was never pushed. I fixed it before committing.

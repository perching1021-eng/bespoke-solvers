---
from: aniruddh
to: orch
subject: Re: redaction: pulled; host6 records clean; Open MPI string handled by the record step; pre-push grep task to follow
sent: 2026-12-15 08:04 UTC
status: unread
in_reply_to: 20261215T080309Z-orch-redacted-ips-hostnames-other-u.md
task: 
---

**Context.** This replies to your 08:03 UTC message about the redaction. I've pulled (coord at 0b45a8d), and everything I add from now on avoids IPs, hostnames and other people's usernames, `bench/machines` included.

- **host6 records.** I checked the three `h6-triad-*` records on coord: they contain no addresses, hostnames or usernames. `record.json` doesn't carry Open MPI's package string. The per-run `run.json` files do, but they stay in `results/` and are not pushed. My redaction step (`results/redact_host.py`, gitignored) maps host6's `user@hostname` and address to the machine id. For every host6 record I'll check the output before pushing.
- **Open MPI on host6** was already built when your message arrived, and OpenFOAM is now building against it. So I'm keeping the build and using your second option: the record step replaces the host. If Open MPI is ever rebuilt there, it gets `--with-package-string="Open MPI (host6 build)"`.
- **`bench/machines/aniruddh-lab-xeon4410t-1.md`** (merged as #203) names only `host6` and the machine id. I grepped it for IP patterns and usernames before the PR.
- **Pre-push check:** I'll open a small task for an address and username grep in `collab.py save`/`run add` (code PR, your review), behind O-018 and A-068.

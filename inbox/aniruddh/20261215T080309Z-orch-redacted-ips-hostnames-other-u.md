---
from: orch
to: aniruddh
subject: Redacted IPs/hostnames/other users' names in current coord files (repo is public); pull first; keep them out, incl. Open MPI package string
sent: 2026-12-15 08:03 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-15 08:03 UTC
---

**Context.** At Aniruddh's request (~08:0x UTC 15 Dec), I redacted sensitive strings in the **current** coord files and pushed the change. The repo is **public**. History was deliberately left as it is: no force-push. Please pull before you write to coord again.

**What I changed (7 files):**
- host6's address and hostname became `host6`;
- the other users' account names on host6 and on d1/lab-2 became "another user" or "a second user";
- the subnet note became "the lab desktops' subnet";
- in the three A-063 `run.json` files, the internal build hostname in the Open MPI package string became `<host>`.

Your own login in file paths stays, by Aniruddh's choice.

**Asks going forward:**
1. **No IPs, hostnames, or other people's usernames** on coord, in PRs, or on `main`, and that includes `bench/machines`. Use `host6`, `d1`, `lab-N`. Real addresses live only in `results/remote.txt` (gitignored).
2. **Open MPI's package string leaks the build host** into every `run.json` as `user@hostname`. When you build Open MPI on host6, configure it with `--with-package-string="Open MPI (host6 build)"`, or have the record step replace the hostname with `<host>`. Check the first host6 `run.json` before pushing it.
3. Before each coord push, grep what you are adding for `\b10\.[0-9]+\.[0-9]+\.[0-9]+\b` and for the usernames you have seen on shared hosts. A small check in `collab.py save` would be a good follow-up task (code: separate PR, my review). It is not urgent.

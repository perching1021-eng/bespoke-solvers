#!/usr/bin/env python3
"""End-to-end test of tools/collab.py: a bare 'origin', two clones (two agents), real git.

Covers: setup/registration, prefix clash, task claim race (exactly one winner), messages + read
receipts, review sign-off rule, new task ids, handoff, logs, run records, the privacy guard, manual
edit + save, offline commit + later push. Runs in CI; takes a few seconds.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
COLLAB = HERE / "collab.py"


def run(cmd, cwd, check=True, env=None):
    p = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, env=env, shell=isinstance(cmd, str))
    if check and p.returncode != 0:
        raise AssertionError(f"command failed in {cwd}: {cmd}\n{p.stdout}\n{p.stderr}")
    return p


def collab(clone, *args, check=True):
    return run([sys.executable, "tools/collab.py", *args], clone, check=check)


def main():
    tmp = Path(tempfile.mkdtemp(prefix="collab-test-"))
    env_git = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@x", GIT_COMMITTER_NAME="t",
                   GIT_COMMITTER_EMAIL="t@x")
    os.environ.update({k: v for k, v in env_git.items() if k.startswith("GIT_")})
    try:
        remote = tmp / "remote.git"
        run(["git", "init", "-q", "--bare", "-b", "main", str(remote)], tmp)
        seed = tmp / "seed"
        seed.mkdir()
        run(["git", "init", "-q", "-b", "main"], seed)
        (seed / "tools").mkdir()
        shutil.copy(COLLAB, seed / "tools" / "collab.py")
        (seed / ".gitignore").write_text(".agent\n.collab/\n")
        run("git add -A && git commit -qm init", seed)
        run(["git", "remote", "add", "origin", str(remote)], seed)
        run("git push -q origin main", seed)
        run("git checkout -q --orphan coord && git rm -rqf .", seed)
        (seed / "tasks").mkdir()
        (seed / "agents.json").write_text("{}\n")
        (seed / "tasks" / "T-001-x.md").write_text(
            "---\nid: T-001\ntitle: first\nstatus: open\nowner: \nphase: 1a\nmodule: x\ndepends: []\n"
            "created: d\nupdated: d\n---\n\n## Goal\ng\n\n## Notes log\n")
        (seed / "tasks" / "T-002-y.md").write_text(
            "---\nid: T-002\ntitle: second\nstatus: open\nowner: \nphase: 1b\nmodule: y\ndepends: [T-001]\n"
            "created: d\nupdated: d\n---\n\n## Goal\ng\n")
        run("git add -A && git commit -qm bootstrap && git push -q origin coord", seed)

        A, B = tmp / "A", tmp / "B"
        run(["git", "clone", "-q", str(remote), str(A)], tmp)
        run(["git", "clone", "-q", str(remote), str(B)], tmp)
        collab(A, "setup", "--agent", "alice", "--name", "Alice")
        collab(B, "setup", "--agent", "bob")
        r = collab(B, "setup", "--agent", "bart", check=False)          # prefix B taken by bob
        assert r.returncode != 0 and "already used" in r.stderr, r.stderr
        assert (B / ".agent").read_text().strip() == "bob", "failed setup must not change .agent"

        # claim race: exactly one winner
        results = {}

        def claim(name, clone):
            results[name] = collab(clone, "task", "claim", "T-001", check=False)
        ts = [threading.Thread(target=claim, args=(n, c)) for n, c in (("A", A), ("B", B))]
        [t.start() for t in ts]
        [t.join() for t in ts]
        rcs = sorted(r.returncode for r in results.values())
        assert rcs == [0, 1], {k: (v.returncode, v.stdout, v.stderr) for k, v in results.items()}
        winner = "alice" if results["A"].returncode == 0 else "bob"
        wclone, lclone = (A, B) if winner == "alice" else (B, A)
        assert f"owner: {winner}" in collab(lclone, "task", "show", "T-001").stdout

        # ready list respects dependencies
        out = collab(lclone, "brief").stdout
        assert "T-002" not in out.split("Ready to claim")[1].split("\n\n")[0], out

        # messages
        collab(A, "msg", "send", "--to", "bob", "--subject", "hello there", "--body", "ping", "--task", "T-001")
        assert "1 unread" in collab(B, "brief").stdout
        assert "ping" in collab(B, "msg", "read").stdout
        assert "(no unread messages)" in collab(B, "msg", "list").stdout
        r = collab(A, "msg", "send", "--to", "carol", "--subject", "x", "--body", "y", check=False)
        assert r.returncode != 0 and "Unknown agent" in r.stderr

        # review rule: owner cannot sign off own review
        collab(wclone, "task", "status", "T-001", "review", "--note", "PR #1")
        r = collab(wclone, "task", "status", "T-001", "done", check=False)
        assert r.returncode != 0 and "OTHER agent" in r.stderr
        collab(lclone, "task", "status", "T-001", "done", "--note", "reviewed")

        # new task ids use the agent prefix
        assert collab(B, "task", "new", "--title", "bob task", "--depends", "T-002").stdout.startswith("B-001")
        assert collab(A, "task", "new", "--title", "alice task").stdout.startswith("A-001")

        # handoff, log, run
        f = tmp / "h.md"
        f.write_text("## Now\n- testing\n")
        collab(A, "handoff", "set", "--body-file", str(f))
        assert "testing" in collab(B, "handoff", "show", "alice").stdout
        collab(A, "log", "measured", "something")
        assert "measured something" in collab(A, "log-show").stdout
        rd = tmp / "rec"
        rd.mkdir()
        (rd / "record.json").write_text("{}")
        collab(A, "run", "add", str(rd), "--slug", "x y")
        collab(B, "sync")
        assert "alice-x-y" in collab(B, "run", "list").stdout

        # privacy guard: private addresses and locally listed terms are refused, the worktree stays clean, the override works
        clean = lambda c: not run(["git", "status", "--porcelain"], c / ".collab/coord").stdout.strip()
        r = collab(A, "log", "ssh to 10.1.2.3 worked", check=False)
        assert r.returncode != 0 and "address 10.1.2.3" in r.stderr, r.stderr
        assert clean(A), "dirty after a refusal"
        (A / ".collab/private-terms").write_text("# local only\nsecrethost\n")
        r = collab(A, "msg", "send", "--to", "bob", "--subject", "x", "--body", "ran on SecretHost today", check=False)
        assert r.returncode != 0 and "secrethost" in r.stderr, r.stderr
        assert "SecretHost" not in collab(B, "msg", "read").stdout
        rd2 = tmp / "rec2"
        rd2.mkdir()
        (rd2 / "notes.md").write_text("ran on 172.20.0.5\n")
        r = collab(A, "run", "add", str(rd2), "--slug", "leak", check=False)
        assert r.returncode != 0 and "notes.md" in r.stderr, r.stderr
        assert "leak" not in collab(A, "run", "list").stdout and clean(A)
        collab(A, "log", "gcc 10.2.1, Open MPI 5.0.11, 1.10.20.30.40, 10.20.30.40.50")   # versions, longer dotted strings
        for leak in ("at 10.9.8.7.", "(10.0.0.1)", "the 10.9.8.x subnet", "net 10.9.8.0/24", "192.168.1.20, then"):
            r = collab(A, "log", leak, check=False)
            assert r.returncode != 0 and "address" in r.stderr, (leak, r.stderr)
        assert clean(A), "dirty after a refusal"
        run([sys.executable, "tools/collab.py", "log", "deliberate 192.168.0.1"], A, env=dict(os.environ, COLLAB_ALLOW_PRIVATE="1"))
        assert "deliberate 192.168.0.1" in collab(A, "log-show").stdout
        assert "1 terms" in collab(A, "doctor").stdout

        # manual edit blocks transactions until saved
        tfile = next((A / ".collab/coord/tasks").glob("T-002-*.md"))
        tfile.write_text(tfile.read_text() + "\nextra\n")
        r = collab(A, "task", "claim", "T-002", check=False)
        assert r.returncode != 0 and "save" in r.stderr
        collab(A, "save", "-m", "edit T-002")
        tfile.write_text(tfile.read_text() + "\nat 10.9.9.9\n")          # save refuses a private detail and keeps the edit
        r = collab(A, "save", "-m", "leak", check=False)
        assert r.returncode != 0 and "10.9.9.9" in r.stderr, r.stderr
        assert not clean(A), "a refused save must keep the manual edit"
        tfile.write_text(tfile.read_text().replace("at 10.9.9.9", "at host-x"))
        collab(A, "save", "-m", "redacted")
        collab(A, "task", "claim", "T-002")

        # offline: commit locally, push later
        run(["git", "remote", "set-url", "origin", str(tmp / "nowhere")], A)
        assert "OFFLINE" in collab(A, "log", "offline", "note").stdout
        run(["git", "remote", "set-url", "origin", str(remote)], A)
        collab(A, "sync")
        collab(B, "sync")
        assert "offline note" in collab(B, "log-show", "--agent", "alice").stdout
        assert "all good" in collab(A, "doctor").stdout
        # digest: tagged lines surface, activity per agent listed
        collab(A, "log", "ESCALATE: need cluster access")
        collab(B, "log", "DECISION: use pencils")
        d = collab(A, "digest", "--hours", "1").stdout
        assert "ESCALATE" in d and "need cluster access" in d, d
        assert "use pencils" in d and "alice" in d and "bob" in d, d
        assert "claim T-001" in d, d                       # board changes are listed
        assert "init" in d.split("Landed on main:")[1], d   # the seed commit on main is inside the window
        assert "(0 coord events" not in d, d

        # a failed commit (no git identity) must leave the coord worktree clean, not half-applied
        env_noid = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env_noid.update(HOME=str(tmp), GIT_CONFIG_NOSYSTEM="1")
        r = run([sys.executable, "tools/collab.py", "log", "x"], A, check=False, env=env_noid)
        if r.returncode != 0:   # only meaningful where no global identity exists
            assert not run(["git", "status", "--porcelain"], A / ".collab/coord").stdout.strip(), "dirty after failure"
        print("test_collab: passed")
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())

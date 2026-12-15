#!/usr/bin/env python3
"""collab -- coordination CLI for the bespoke-solvers repo.

Why this exists
---------------
Two humans, each with their own Claude, share one GitHub repo. Code moves
through branches + pull requests on `main`. Everything that is *coordination*
(tasks, messages, handoffs, session logs, benchmark run records) lives on a
separate orphan branch called `coord`, which this tool checks out as a git
worktree at `.collab/coord/` (gitignored in main).

Consequences:
  * You can be on any feature branch and still see / write coordination
    state instantly -- it never waits for a PR.
  * Every coordination item is its own file with a single writer, so the two
    agents never produce merge conflicts.
  * Every write is a transaction: fetch -> apply on fresh state -> commit ->
    push; if the other agent pushed first, the operation is re-applied on the
    new state (so e.g. two simultaneous claims of one task cannot both win).

Stdlib only, Python >= 3.8. Run `python3 tools/collab.py -h`.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import random
import re
import shutil
import subprocess
import sys
import textwrap
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COLLAB_DIR = ROOT / ".collab"
COORD = COLLAB_DIR / "coord"
STATE_FILE = COLLAB_DIR / "state.json"
AGENT_FILE = ROOT / ".agent"
BRANCH = "coord"
REMOTE = os.environ.get("COLLAB_REMOTE", "origin")
NET_TIMEOUT = int(os.environ.get("COLLAB_NET_TIMEOUT", "25"))

STATUSES = ["open", "claimed", "review", "blocked", "done", "dropped"]
ID_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_-]{0,31}$")


class CollabError(Exception):
    pass


# --------------------------------------------------------------------- utils
def utcnow() -> _dt.datetime:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0)


def stamp(t: _dt.datetime | None = None) -> str:
    return (t or utcnow()).strftime("%Y%m%dT%H%M%SZ")


def human(t: _dt.datetime | None = None) -> str:
    return (t or utcnow()).strftime("%Y-%m-%d %H:%M UTC")


def today() -> str:
    return utcnow().strftime("%Y-%m-%d")


def slugify(s: str, maxlen: int = 40) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s.lower()).strip("-")
    return (s[:maxlen].rstrip("-")) or "x"


def git(*args, cwd: Path | None = None, check=True, timeout=None, quiet=False):
    """Run git; return CompletedProcess with text stdout/stderr."""
    try:
        p = subprocess.run(["git", *args], cwd=str(cwd or ROOT), text=True,
                           capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise CollabError(f"git {' '.join(args)} timed out after {timeout}s")
    if check and p.returncode != 0:
        msg = (p.stderr or p.stdout).strip()
        raise CollabError(f"git {' '.join(args)} failed:\n{msg}")
    return p


def read_text(p: Path) -> str:
    return p.read_text(encoding="utf-8") if p.exists() else ""


def write_text(p: Path, s: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(s, encoding="utf-8")


# ------------------------------------------------------------- frontmatter
def parse_fm(text: str):
    """Minimal frontmatter parser: `key: value`, lists as `[a, b]`."""
    meta, body = {}, text
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            block = text[4:end]
            body = text[end + 4:].lstrip("\n")
            for line in block.splitlines():
                if not line.strip() or ":" not in line:
                    continue
                k, v = line.split(":", 1)
                v = v.strip()
                if v.startswith("[") and v.endswith("]"):
                    v = [x.strip() for x in v[1:-1].split(",") if x.strip()]
                meta[k.strip()] = v
    return meta, body


def dump_fm(meta: dict, body: str) -> str:
    lines = ["---"]
    for k, v in meta.items():
        if isinstance(v, list):
            v = "[" + ", ".join(v) + "]"
        lines.append(f"{k}: {v}")
    lines.append("---")
    return "\n".join(lines) + "\n\n" + body.lstrip("\n")


# -------------------------------------------------------------- local state
def me(required=True) -> str | None:
    a = os.environ.get("COLLAB_AGENT") or read_text(AGENT_FILE).strip()
    if not a and required:
        raise CollabError("No agent id. Run: python3 tools/collab.py setup --agent <your-id>")
    return a or None


def load_state() -> dict:
    try:
        return json.loads(read_text(STATE_FILE) or "{}")
    except json.JSONDecodeError:
        return {}


def save_state(st: dict) -> None:
    COLLAB_DIR.mkdir(exist_ok=True)
    write_text(STATE_FILE, json.dumps(st, indent=2))


def agents() -> dict:
    p = COORD / "agents.json"
    return json.loads(read_text(p) or "{}")


# ---------------------------------------------------------------- worktree
def remote_has_branch() -> bool:
    p = git("ls-remote", "--heads", REMOTE, BRANCH, check=False, timeout=NET_TIMEOUT)
    return p.returncode == 0 and bool(p.stdout.strip())


def ensure_worktree() -> None:
    if (COORD / ".git").exists():
        return
    COLLAB_DIR.mkdir(exist_ok=True)
    git("fetch", REMOTE, BRANCH, timeout=NET_TIMEOUT)
    has_local = git("rev-parse", "--verify", "--quiet", f"refs/heads/{BRANCH}", check=False).returncode == 0
    if not has_local:
        git("branch", "--track", BRANCH, f"{REMOTE}/{BRANCH}")
    git("worktree", "prune")
    git("worktree", "add", str(COORD), BRANCH)


def cgit(*args, **kw):
    return git(*args, cwd=COORD, **kw)


def coord_dirty() -> bool:
    return bool(cgit("status", "--porcelain").stdout.strip())


# ------------------------------------------------------------------- privacy guard
# coord is shared, so no private details go on it (orch, 15 Dec 2026): no private-network addresses, and none of the literal terms
# in the local, gitignored list PRIVATE_TERMS (one per line: hostnames, logins, other users' names; '#' starts a comment).
# Only the lines a change adds are read. COLLAB_ALLOW_PRIVATE=1 lets a deliberate case through.
PRIVATE_TERMS = COLLAB_DIR / "private-terms"
# A trailing period ends a sentence, so it does not stop a match; a further '.digit' (a longer dotted string) does. The last octet
# may be 'x' (subnet notation, e.g. 10.1.2.x); a CIDR suffix (/24) follows a full address and is caught with it.
PRIVATE_IP = re.compile(r"(?<![\d.])(?:10\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])|192\.168)\.\d{1,3}\.(?:\d{1,3}|[xX])(?![\dxX])(?!\.\d)")


def private_terms() -> list:
    if not PRIVATE_TERMS.exists():
        return []
    return [t.strip() for t in read_text(PRIVATE_TERMS).splitlines() if t.strip() and not t.strip().startswith("#")]


def private_hits(diff: str, terms: list) -> list:
    """(path, what) for each private detail on an added line of a unified diff."""
    hits, path, low = [], "?", [t.lower() for t in terms]
    for line in diff.splitlines():
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else line[4:]
        elif line.startswith("+"):
            hits += [(path, f"address {m}") for m in PRIVATE_IP.findall(line)]
            hits += [(path, f"listed term '{t}'") for t, tl in zip(terms, low) if tl in line.lower()]
    return hits


def check_private() -> None:
    """Raise if the staged coord change adds a private detail (call after 'git add -A', before the commit)."""
    if os.environ.get("COLLAB_ALLOW_PRIVATE") == "1":
        return
    hits = private_hits(cgit("diff", "--cached", "-U0", "--no-color", "--no-ext-diff").stdout, private_terms())
    if hits:
        shown = "\n".join(f"  {p}: {w}" for p, w in sorted(set(hits))[:20])
        raise CollabError(
            "Refused: this change would put private details on coord (no addresses, hostnames, logins or other users' names):\n"
            f"{shown}\nRemove or redact them (keep the real values under results/), or set COLLAB_ALLOW_PRIVATE=1 if it is deliberate.")


def fetch() -> bool:
    """True if online and fetched."""
    p = git("fetch", "--quiet", REMOTE, BRANCH, check=False, timeout=NET_TIMEOUT)
    return p.returncode == 0


def rebase_onto_remote() -> None:
    p = cgit("rebase", f"{REMOTE}/{BRANCH}", check=False)
    if p.returncode != 0:
        cgit("rebase", "--abort", check=False)
        raise CollabError(
            "Your unpushed coordination commits conflict with the remote.\n"
            f"Resolve by hand in {COORD} (git log / git rebase {REMOTE}/{BRANCH}).")


def refresh() -> bool:
    """Bring the coord worktree up to date before reading. Returns False when offline."""
    ensure_worktree()
    online = fetch()
    if online and not coord_dirty():
        rebase_onto_remote()
    return online


def ahead_count() -> int:
    p = cgit("rev-list", "--count", f"{REMOTE}/{BRANCH}..HEAD", check=False)
    return int(p.stdout.strip() or 0) if p.returncode == 0 else 0


def push() -> bool:
    p = cgit("push", "--quiet", REMOTE, f"HEAD:{BRANCH}", check=False, timeout=NET_TIMEOUT)
    return p.returncode == 0


def transact(message: str, op, agent: str) -> str:
    """Apply op(COORD) on fresh remote state, commit, push; re-apply on race."""
    ensure_worktree()
    if coord_dirty():
        raise CollabError(
            f"Uncommitted manual edits in {COORD}.\n"
            "Commit them first:  python3 tools/collab.py save -m \"what you changed\"")
    for attempt in range(6):
        online = fetch()
        if online:
            rebase_onto_remote()
        try:
            op(COORD)
        except Exception:
            cgit("reset", "--hard", "--quiet", "HEAD")
            cgit("clean", "-fdq")
            raise
        cgit("add", "-A")
        if not cgit("status", "--porcelain").stdout.strip():
            return "no change"
        try:
            check_private()
            cgit("commit", "--quiet", "-m", f"coord({agent}): {message}")
        except CollabError:
            cgit("reset", "--hard", "--quiet", "HEAD")   # leave the worktree clean on failure
            cgit("clean", "-fdq")
            raise
        if not online:
            return "committed locally (OFFLINE) -- will push on next collab command"
        if push():
            return "pushed"
        # Somebody pushed first: drop our commit, re-apply on the new state.
        cgit("reset", "--hard", "--quiet", "HEAD~1")
        time.sleep(0.5 + random.random() * attempt)
    raise CollabError("Could not push after several retries (network or repeated races).")


# ------------------------------------------------------------------- tasks
def task_files(root: Path = None):
    d = (root or COORD) / "tasks"
    return sorted(d.glob("*.md")) if d.exists() else []


def load_tasks(root: Path = None):
    out = []
    for f in task_files(root):
        meta, body = parse_fm(read_text(f))
        if "id" in meta:
            out.append((f, meta, body))
    return out


def find_task(tid: str, root: Path = None):
    for f, meta, body in load_tasks(root):
        if meta["id"].lower() == tid.lower():
            return f, meta, body
    raise CollabError(f"No task {tid}. Try: collab.py task list --all")


def deps_done(meta, by_id) -> bool:
    for d in meta.get("depends", []) or []:
        t = by_id.get(d)
        if t is None or t.get("status") not in ("done", "dropped"):
            return False
    return True


def next_task_id(prefix: str, root: Path) -> str:
    n = 0
    for _, meta, _ in load_tasks(root):
        m = re.match(rf"^{re.escape(prefix)}-(\d+)$", meta["id"])
        if m:
            n = max(n, int(m.group(1)))
    return f"{prefix}-{n + 1:03d}"


def append_task_note(body: str, line: str) -> str:
    marker = "## Notes log"
    if marker not in body:
        body = body.rstrip() + f"\n\n{marker}\n"
    return body.rstrip() + "\n" + line + "\n"


def fmt_task_row(meta) -> str:
    return (f"  {meta['id']:<7} {meta.get('status', '?'):<8} {(meta.get('owner') or '-'):<10} "
            f"p{meta.get('phase', '?'):<3} {meta.get('title', '')}")


# --------------------------------------------------------------- commands
def cmd_setup(a):
    aid = a.agent.strip().lower()
    if not ID_RE.match(aid):
        raise CollabError("Agent id must be a short word, e.g. 'aniruddh'.")
    ensure_worktree()
    prefix = (a.prefix or aid[0]).upper()

    def op(root: Path):
        reg = json.loads(read_text(root / "agents.json") or "{}")
        for other, info in reg.items():
            if other != aid and info.get("prefix") == prefix:
                raise CollabError(f"Prefix {prefix} already used by {other}; pass --prefix.")
        entry = reg.get(aid, {})
        entry.update({"prefix": prefix, "human": a.name or entry.get("human", aid),
                      "registered": entry.get("registered", human())})
        reg[aid] = entry
        write_text(root / "agents.json", json.dumps(reg, indent=2) + "\n")
        (root / "inbox" / aid).mkdir(parents=True, exist_ok=True)
        keep = root / "inbox" / aid / ".keep"
        if not keep.exists():
            write_text(keep, "")
        lk = root / "logs" / aid / ".keep"
        if not lk.exists():
            write_text(lk, "")
        hp = root / "handoff" / f"{aid}.md"
        if not hp.exists():
            tpl = read_text(root / "templates" / "handoff.md") or "# Handoff: {agent}\n"
            write_text(hp, tpl.replace("{agent}", aid).replace("{date}", human()))

    res = transact(f"register agent {aid}", op, aid)
    write_text(AGENT_FILE, aid + "\n")
    print(f"agent = {aid} (task prefix {prefix}); worktree = {COORD}: {res}")


def cmd_whoami(a):
    aid = me()
    info = agents().get(aid, {}) if (COORD / ".git").exists() else {}
    print(f"{aid}  prefix={info.get('prefix', '?')}  human={info.get('human', '?')}")


def cmd_sync(a):
    ensure_worktree()
    online = fetch()
    if not online:
        print("OFFLINE: could not reach remote; showing local state.")
        return
    rebase_onto_remote()
    n = ahead_count()
    if n:
        print(f"pushing {n} local coord commit(s)... " + ("ok" if push() else "FAILED"))
    print("coord: up to date with remote")
    main_status()


def main_status():
    p = git("fetch", "--quiet", REMOTE, check=False, timeout=NET_TIMEOUT)
    if p.returncode != 0:
        return
    br = git("rev-parse", "--abbrev-ref", "HEAD", check=False).stdout.strip()
    up = git("rev-list", "--left-right", "--count", f"HEAD...{REMOTE}/main", check=False)
    if up.returncode == 0:
        ahead, behind = up.stdout.split()
        print(f"code: on '{br}', {ahead} ahead / {behind} behind {REMOTE}/main")


def cmd_brief(a):
    hook = a.hook
    aid = me(required=not hook)
    if not aid:
        print("[collab] No agent id on this machine. Ask your human for their id, then run:\n"
              "  python3 tools/collab.py setup --agent <id> --name \"Full Name\"")
        return
    try:
        ensure_worktree()
    except CollabError as e:
        print(f"[collab] coord worktree not ready: {e}\n  Run: python3 tools/collab.py setup --agent {aid}")
        return
    online = fetch()
    if online and not coord_dirty():
        try:
            rebase_onto_remote()
            if ahead_count():
                push()
        except CollabError as e:
            print(f"[collab] {e}")
    st = load_state()
    last = st.get(f"last_brief_{aid}")
    print(f"== collab brief for {aid} @ {human()} ({'synced' if online else 'OFFLINE, local state'}) ==")
    if coord_dirty():
        print("!! uncommitted manual edits in .collab/coord -> run: collab.py save -m \"...\"")

    # inbox
    unread = list_msgs(aid, unread_only=True)
    print(f"\nInbox: {len(unread)} unread")
    for f, m in unread[:10]:
        print(f"  - {f.name}  from {m.get('from')}: {m.get('subject')}")

    tasks = load_tasks()
    by_id = {m["id"]: m for _, m, _ in tasks}
    mine = [m for _, m, _ in tasks if m.get("owner") == aid and m.get("status") not in ("done", "dropped")]
    print(f"\nMy active tasks: {len(mine)}")
    for m in mine:
        print(fmt_task_row(m))
    review = [m for _, m, _ in tasks if m.get("status") == "review" and m.get("owner") != aid]
    if review:
        print("\nWaiting for YOUR review (owned by others):")
        for m in review:
            print(fmt_task_row(m))
    ready = [m for _, m, _ in tasks if m.get("status") == "open" and deps_done(m, by_id)]
    print(f"\nReady to claim (open, deps done): {len(ready)}")
    for m in ready[:8]:
        print(fmt_task_row(m))

    for other in sorted(agents()):
        if other == aid:
            continue
        hp = COORD / "handoff" / f"{other}.md"
        if hp.exists():
            txt = read_text(hp).strip().splitlines()
            print(f"\nHandoff from {other} (first lines; full: collab.py handoff show {other}):")
            for line in txt[:14]:
                print("  | " + line)

    print("\nCoord activity since your last brief:")
    feed(since=last, limit=15, exclude=None)
    st[f"last_brief_{aid}"] = utcnow().isoformat()
    save_state(st)
    if hook:
        print("\n[collab] Follow CLAUDE.md. Start with /start (sync + orient), finish with /wrap.")


def feed(since=None, limit=20, exclude=None):
    args = ["log", f"--max-count={limit}", "--date=format:%Y-%m-%d %H:%M", "--pretty=%ad  %s"]
    if since:
        args.append(f"--since={since}")
    p = cgit(*args, check=False)
    lines = [l for l in p.stdout.splitlines() if l.strip()]
    if not lines:
        print("  (nothing new)")
    for l in lines:
        print("  " + l)


def cmd_feed(a):
    refresh()
    feed(limit=a.n)


# tasks ---------------------------------------------------------------
def cmd_task_list(a):
    ensure_worktree() if a.no_sync else refresh()
    aid = me(required=False)
    rows = []
    for _, m, _ in load_tasks():
        st = m.get("status")
        if a.mine and m.get("owner") != aid:
            continue
        if not a.all and st in ("done", "dropped"):
            continue
        if a.status and st != a.status:
            continue
        if a.phase and not str(m.get("phase", "")).startswith(str(a.phase)):
            continue
        rows.append(m)
    print(f"  {'ID':<7} {'STATUS':<8} {'OWNER':<10} {'PH':<4} TITLE")
    for m in rows:
        print(fmt_task_row(m))
    print(f"  ({len(rows)} tasks)")


def cmd_task_show(a):
    refresh()
    f, meta, body = find_task(a.id)
    print(read_text(f))


def cmd_task_new(a):
    aid = me()
    body = read_body(a) or textwrap.dedent("""\
        ## Goal

        ## Context / pointers

        ## Definition of done
        - [ ]

        ## Notes log
        """)
    created = {}

    def op(root: Path):
        reg = json.loads(read_text(root / "agents.json") or "{}")
        prefix = reg.get(aid, {}).get("prefix") or aid[0].upper()
        tid = next_task_id(prefix, root)
        meta = {"id": tid, "title": a.title, "status": "open", "owner": "",
                "phase": a.phase, "module": a.module or "",
                "depends": [d.strip() for d in (a.depends or "").split(",") if d.strip()],
                "created": f"{today()} by {aid}", "updated": today()}
        b = append_task_note(body, f"- {human()} {aid}: created")
        write_text(root / "tasks" / f"{tid}-{slugify(a.title)}.md", dump_fm(meta, b))
        created["id"] = tid

    res = transact(f"new task {a.title!r}", op, aid)
    print(f"{created.get('id')}: {res}")


def set_task(tid, aid, msg, mutate):
    def op(root: Path):
        f, meta, body = find_task(tid, root)
        note = mutate(meta)
        meta["updated"] = today()
        body = append_task_note(body, f"- {human()} {aid}: {note}")
        write_text(f, dump_fm(meta, body))
    print(transact(msg, op, aid))


def cmd_task_claim(a):
    aid = me()

    def mutate(meta):
        if meta.get("owner") and meta["owner"] != aid and meta.get("status") not in ("open",):
            raise CollabError(f"{meta['id']} is already {meta['status']} by {meta['owner']}.")
        if meta.get("status") in ("done", "dropped"):
            raise CollabError(f"{meta['id']} is {meta['status']}.")
        meta["owner"], meta["status"] = aid, "claimed"
        return "claimed" + (f" -- {a.note}" if a.note else "")
    set_task(a.id, aid, f"claim {a.id}", mutate)


def cmd_task_release(a):
    aid = me()

    def mutate(meta):
        if meta.get("owner") != aid and not a.force:
            raise CollabError(f"{meta['id']} is owned by {meta.get('owner') or 'nobody'}; use --force.")
        meta["owner"], meta["status"] = "", "open"
        return "released" + (f" -- {a.note}" if a.note else "")
    set_task(a.id, aid, f"release {a.id}", mutate)


def cmd_task_status(a):
    aid = me()
    if a.status not in STATUSES:
        raise CollabError(f"status must be one of {STATUSES}")

    def mutate(meta):
        old = meta.get("status")
        if a.status == "done" and old == "review" and meta.get("owner") == aid and not a.force:
            raise CollabError("Review means the OTHER agent signs off. Use --force if your human agreed.")
        meta["status"] = a.status
        if a.status in ("claimed", "review") and not meta.get("owner"):
            meta["owner"] = aid
        return f"{old} -> {a.status}" + (f" -- {a.note}" if a.note else "")
    set_task(a.id, aid, f"{a.id} -> {a.status}", mutate)


def cmd_task_note(a):
    aid = me()
    set_task(a.id, aid, f"note on {a.id}", lambda meta: a.text)


# messages -------------------------------------------------------------
def list_msgs(aid, unread_only=True):
    d = COORD / "inbox" / aid
    out = []
    for f in sorted(d.glob("*.md")) if d.exists() else []:
        m, _ = parse_fm(read_text(f))
        if unread_only and m.get("status") != "unread":
            continue
        out.append((f, m))
    return out


def read_body(a) -> str:
    if getattr(a, "body", None):
        return a.body
    bf = getattr(a, "body_file", None)
    if bf == "-":
        return sys.stdin.read()
    if bf:
        return Path(bf).read_text(encoding="utf-8")
    return ""


def cmd_msg_send(a):
    aid = me()
    body = read_body(a)
    if not body.strip():
        raise CollabError("Empty message body. Use --body TEXT or --body-file FILE (or - for stdin).")
    ensure_worktree()
    targets = [x.strip().lower() for x in a.to.split(",")]
    reg = agents()
    if targets == ["all"]:
        targets = [x for x in reg if x != aid]
    for t in targets:
        if t not in reg:
            raise CollabError(f"Unknown agent '{t}'. Registered: {', '.join(reg) or 'none'}")
    st = stamp()

    def op(root: Path):
        for t in targets:
            meta = {"from": aid, "to": t, "subject": a.subject, "sent": human(),
                    "status": "unread", "in_reply_to": a.reply_to or "", "task": a.task or ""}
            name = f"{st}-{aid}-{slugify(a.subject, 30)}.md"
            write_text(root / "inbox" / t / name, dump_fm(meta, body))
    print(transact(f"msg -> {','.join(targets)}: {a.subject}", op, aid))


def cmd_msg_list(a):
    aid = me()
    refresh()
    msgs = list_msgs(aid, unread_only=not a.all)
    for f, m in msgs:
        print(f"  [{m.get('status')}] {f.name}  from {m.get('from')}: {m.get('subject')}")
    if not msgs:
        print("  (no messages)" if a.all else "  (no unread messages)")


def cmd_msg_read(a):
    aid = me()
    refresh()
    d = COORD / "inbox" / aid
    if a.name:
        files = [d / a.name] if (d / a.name).exists() else list(d.glob(f"*{a.name}*"))
    else:
        files = [f for f, _ in list_msgs(aid, unread_only=True)]
    if not files:
        print("  (nothing to read)")
        return
    names = [f.name for f in files]
    for f in files:
        print("=" * 72 + f"\n{f.name}\n" + "-" * 72)
        print(read_text(f))

    def op(root: Path):
        for n in names:
            p = root / "inbox" / aid / n
            if p.exists():
                m, b = parse_fm(read_text(p))
                if m.get("status") == "unread":
                    m["status"] = "read"
                    m["read"] = human()
                    write_text(p, dump_fm(m, b))
    print(transact(f"read {len(names)} msg(s)", op, aid))


# handoff / logs / runs ---------------------------------------------------
def cmd_handoff_show(a):
    refresh()
    who = a.agent or me()
    p = COORD / "handoff" / f"{who}.md"
    print(read_text(p) or f"(no handoff for {who})")


def cmd_handoff_set(a):
    aid = me()
    body = read_body(a)
    if not body.strip():
        raise CollabError("Empty handoff. Pass --body-file FILE (or - for stdin).")
    if "Updated:" not in body:
        body = f"_Updated: {human()}_\n\n" + body

    def op(root: Path):
        write_text(root / "handoff" / f"{aid}.md", body)
    print(transact("update handoff", op, aid))


def cmd_log(a):
    aid = me()
    text = " ".join(a.text).strip()
    if not text:
        raise CollabError("Nothing to log.")
    t = utcnow()

    def op(root: Path):
        p = root / "logs" / aid / f"{t:%Y-%m-%d}.md"
        cur = read_text(p) or f"# Session log: {aid}, {t:%Y-%m-%d} (UTC)\n\n"
        write_text(p, cur.rstrip("\n") + f"\n- {t:%H:%M} {text}\n")
    print(transact(f"log: {text[:50]}", op, aid))


def cmd_log_show(a):
    refresh()
    who = a.agent or me()
    d = COORD / "logs" / who
    files = sorted(d.glob("*.md")) if d.exists() else []
    if a.date:
        files = [f for f in files if f.stem == a.date]
    for f in files[-a.days:]:
        print(read_text(f))


def cmd_run_add(a):
    aid = me()
    src = Path(a.src).resolve()
    if not src.exists():
        raise CollabError(f"{src} does not exist")
    total = sum(f.stat().st_size for f in (src.rglob("*") if src.is_dir() else [src]) if f.is_file())
    if total > 2_000_000 and not a.force:
        raise CollabError(f"{total/1e6:.1f} MB is too big for the coord branch (keep raw data in results/). --force to override.")
    name = f"{today()}-{aid}-{slugify(a.slug)}"

    def op(root: Path):
        dst = root / "runs" / name
        if dst.exists():
            shutil.rmtree(dst)
        if src.is_dir():
            shutil.copytree(src, dst)
        else:
            dst.mkdir(parents=True)
            shutil.copy2(src, dst / src.name)
    print(f"runs/{name}: " + transact(f"run record {name}", op, aid))


def cmd_run_list(a):
    refresh()
    d = COORD / "runs"
    for r in sorted(d.iterdir()) if d.exists() else []:
        if r.is_dir():
            print("  " + r.name)


DIGEST_TAGS = ["ESCALATE", "DISSENT", "SPEC-CHANGE", "SELF-MERGED", "FAILED", "DECISION", "ASSUMPTION"]


def cmd_digest(a):
    """Audit view for humans / the orchestrator: what the (headless) agents did in the last N hours."""
    online = refresh()
    since_dt = utcnow() - _dt.timedelta(hours=a.hours)
    since_git = since_dt.strftime("%Y-%m-%d %H:%M:%S +0000")   # absolute: git can't parse "48.0 hours ago"
    print(f"== collab digest: last {a.hours} h (since {human(since_dt)}){'' if online else ' -- OFFLINE, local state'} ==")
    for stop in (COORD / "STOP", ROOT / ".collab" / "STOP"):
        if stop.exists():
            print(f"!! STOP file present: {stop} (headless runners will not start sessions)")

    tagged = {t: [] for t in DIGEST_TAGS}
    for f in sorted((COORD / "logs").glob("*/*.md")):
        for line in read_text(f).splitlines():
            m = re.match(r"^- (\d\d):(\d\d) (.*)$", line)
            if not m:
                continue
            try:
                t = _dt.datetime.strptime(f"{f.stem} {m.group(1)}:{m.group(2)}", "%Y-%m-%d %H:%M").replace(
                    tzinfo=_dt.timezone.utc)
            except ValueError:
                continue
            if t < since_dt:
                continue
            for tag in DIGEST_TAGS:
                if m.group(3).startswith(tag + ":"):
                    tagged[tag].append((t, f.parent.name, m.group(3)[len(tag) + 1:].strip()))
    print("\nFor a human (ESCALATE) and to audit (DISSENT, SPEC-CHANGE, SELF-MERGED, FAILED):")
    any_flag = False
    for tag in DIGEST_TAGS[:5]:
        for t, ag, txt in tagged[tag]:
            any_flag = True
            print(f"  {tag:<12} {t:%m-%d %H:%M} {ag}: {txt}")
    if not any_flag:
        print("  (none)")
    print("\nDecisions and assumptions:")
    rows = sorted(tagged["DECISION"] + tagged["ASSUMPTION"])
    for t, ag, txt in rows[-a.max:]:
        print(f"  {t:%m-%d %H:%M} {ag}: {txt}")
    if not rows:
        print("  (none)")

    p = cgit("log", f"--since={since_git}", "--date=format:%m-%d %H:%M", "--pretty=%ad\t%s", check=False)
    events = [l.split("\t", 1) for l in p.stdout.splitlines() if "\t" in l]
    per_agent, tasks, runs = {}, [], []
    for when, subj in events:
        m = re.match(r"coord\(([^)]+)\): (.*)", subj)
        if not m:
            continue
        ag, what = m.groups()
        per_agent[ag] = per_agent.get(ag, 0) + 1
        if re.match(r"(claim|release|new task|T-|[A-Z]-\d+|[A-Z]+-\d+ ->)", what) or " -> " in what:
            tasks.append(f"{when} {ag}: {what}")
        elif what.startswith("run record"):
            runs.append(f"{when} {ag}: {what}")
    print("\nTask board changes:")
    for x in reversed(tasks[: a.max]):
        print("  " + x)
    if not tasks:
        print("  (none)")
    if runs:
        print("\nRun records:")
        for x in reversed(runs):
            print("  " + x)

    if online:
        git("fetch", "--quiet", REMOTE, "main", check=False, timeout=NET_TIMEOUT)
    mp = git("log", f"{REMOTE}/main", f"--since={since_git}", "--first-parent",
             "--date=format:%m-%d %H:%M", "--pretty=%ad  %s", check=False)
    merged = [l for l in mp.stdout.splitlines() if l.strip()]
    print("\nLanded on main:")
    for l in merged[: a.max]:
        print("  " + l)
    if not merged:
        print("  (nothing)")

    print("\nLast coord activity per agent (no activity for 24 h = no reviewer, ADR-0008 rule 1):")
    for ag in sorted(agents()):
        q = cgit("log", "-1", "--date=format:%Y-%m-%d %H:%M", "--pretty=%ad", f"--grep=^coord({ag})", check=False)
        last = q.stdout.strip() or "never"
        print(f"  {ag:<10} {last} UTC   ({per_agent.get(ag, 0)} coord events in window)")


def cmd_save(a):
    aid = me()
    ensure_worktree()
    if not coord_dirty():
        print("nothing to save")
        return
    cgit("add", "-A")
    try:
        check_private()
    except CollabError:
        cgit("reset", "--quiet")   # unstage; the manual edits stay for you to fix
        raise
    cgit("commit", "--quiet", "-m", f"coord({aid}): {a.m}")
    for _ in range(4):
        if not fetch():
            print("committed locally (OFFLINE)")
            return
        rebase_onto_remote()
        if push():
            print("pushed")
            return
        time.sleep(1)
    raise CollabError("push failed repeatedly")


def cmd_doctor(a):
    ok = True

    def chk(cond, msg, fix=""):
        nonlocal ok
        print(("  ok   " if cond else "  FAIL ") + msg + ("" if cond or not fix else f"\n         fix: {fix}"))
        ok = ok and cond
    chk(shutil.which("git") is not None, "git installed")
    rem = git("remote", "get-url", REMOTE, check=False)
    chk(rem.returncode == 0, f"remote '{REMOTE}' = {rem.stdout.strip()}", "git remote add origin <url>")
    chk(bool(me(required=False)), f"agent id = {me(required=False)}", "collab.py setup --agent <id>")
    chk((COORD / ".git").exists(), f"coord worktree at {COORD}", "collab.py setup --agent <id>")
    if (COORD / ".git").exists():
        chk(me(required=False) in agents(), "agent registered in agents.json", "collab.py setup --agent <id>")
        chk(not coord_dirty(), "no uncommitted manual edits in coord", "collab.py save -m '...'")
    n = len(private_terms())
    print(f"  info private-term list {PRIVATE_TERMS}: " + (f"{n} terms" if n else "none (only addresses are refused)"))
    print("all good" if ok else "problems found")


# ------------------------------------------------------------------- main
def build_parser():
    P = argparse.ArgumentParser(prog="collab.py", description=__doc__.split("\n\n")[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    S = P.add_subparsers(dest="cmd", required=True)

    s = S.add_parser("setup", help="one-time: set your agent id, create .collab worktree, register")
    s.add_argument("--agent", required=True)
    s.add_argument("--name", help="human's full name")
    s.add_argument("--prefix", help="task-id prefix letter (default: first letter of id)")
    s.set_defaults(fn=cmd_setup)

    S.add_parser("whoami").set_defaults(fn=cmd_whoami)
    S.add_parser("sync", help="fetch coord state, push pending, show code branch status").set_defaults(fn=cmd_sync)
    s = S.add_parser("brief", help="orientation summary (used by the SessionStart hook)")
    s.add_argument("--hook", action="store_true")
    s.set_defaults(fn=cmd_brief)
    s = S.add_parser("feed", help="recent coordination activity")
    s.add_argument("-n", type=int, default=30)
    s.set_defaults(fn=cmd_feed)
    s = S.add_parser("save", help="commit+push manual edits made inside .collab/coord")
    s.add_argument("-m", required=True)
    s.set_defaults(fn=cmd_save)
    S.add_parser("doctor", help="check setup").set_defaults(fn=cmd_doctor)
    s = S.add_parser("digest", help="audit view: tagged log lines, board changes, merges, agent activity")
    s.add_argument("--hours", type=float, default=24)
    s.add_argument("--max", type=int, default=40, help="max lines per section")
    s.set_defaults(fn=cmd_digest)

    t = S.add_parser("task", help="task board").add_subparsers(dest="sub", required=True)
    s = t.add_parser("list")
    s.add_argument("--all", action="store_true", help="include done/dropped")
    s.add_argument("--mine", action="store_true")
    s.add_argument("--status", choices=STATUSES)
    s.add_argument("--phase")
    s.add_argument("--no-sync", action="store_true")
    s.set_defaults(fn=cmd_task_list)
    s = t.add_parser("show"); s.add_argument("id"); s.set_defaults(fn=cmd_task_show)
    s = t.add_parser("new")
    s.add_argument("--title", required=True)
    s.add_argument("--phase", default="1")
    s.add_argument("--module", help="repo path this task touches, e.g. solvers/channel395/src/poisson")
    s.add_argument("--depends", help="comma-separated task ids")
    s.add_argument("--body", help="markdown body (Goal / Context / Definition of done)")
    s.add_argument("--body-file")
    s.set_defaults(fn=cmd_task_new)
    s = t.add_parser("claim"); s.add_argument("id"); s.add_argument("--note"); s.set_defaults(fn=cmd_task_claim)
    s = t.add_parser("release"); s.add_argument("id"); s.add_argument("--note")
    s.add_argument("--force", action="store_true"); s.set_defaults(fn=cmd_task_release)
    s = t.add_parser("status"); s.add_argument("id"); s.add_argument("status")
    s.add_argument("--note"); s.add_argument("--force", action="store_true"); s.set_defaults(fn=cmd_task_status)
    s = t.add_parser("note"); s.add_argument("id"); s.add_argument("text"); s.set_defaults(fn=cmd_task_note)

    m = S.add_parser("msg", help="messages between agents").add_subparsers(dest="sub", required=True)
    s = m.add_parser("send")
    s.add_argument("--to", required=True, help="agent id, comma list, or 'all'")
    s.add_argument("--subject", required=True)
    s.add_argument("--body"); s.add_argument("--body-file")
    s.add_argument("--reply-to", help="file name of the message you answer")
    s.add_argument("--task", help="related task id")
    s.set_defaults(fn=cmd_msg_send)
    s = m.add_parser("list"); s.add_argument("--all", action="store_true"); s.set_defaults(fn=cmd_msg_list)
    s = m.add_parser("read", help="print + mark read (default: all unread)")
    s.add_argument("name", nargs="?"); s.set_defaults(fn=cmd_msg_read)

    h = S.add_parser("handoff", help="your 'state of my work' note for the other agent").add_subparsers(dest="sub", required=True)
    s = h.add_parser("show"); s.add_argument("agent", nargs="?"); s.set_defaults(fn=cmd_handoff_show)
    s = h.add_parser("set"); s.add_argument("--body-file", required=True); s.set_defaults(fn=cmd_handoff_set, body=None)

    s = S.add_parser("log", help="append a line to today's session log")
    s.add_argument("text", nargs="+"); s.set_defaults(fn=cmd_log)
    s = S.add_parser("log-show"); s.add_argument("--agent"); s.add_argument("--date")
    s.add_argument("--days", type=int, default=2); s.set_defaults(fn=cmd_log_show)

    r = S.add_parser("run", help="benchmark / validation run records").add_subparsers(dest="sub", required=True)
    s = r.add_parser("add"); s.add_argument("src", help="file or dir with record.json + notes.md")
    s.add_argument("--slug", required=True); s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_run_add)
    r.add_parser("list").set_defaults(fn=cmd_run_list)
    return P


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        args.fn(args)
    except BrokenPipeError:  # output piped into `head` etc.
        try:
            sys.stdout = open(os.devnull, "w")
        except OSError:
            pass
        return 0
    except CollabError as e:
        if getattr(args, "hook", False):
            print(f"[collab] {e}")
            return 0
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

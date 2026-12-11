#!/usr/bin/env python3
"""Repo structure / documentation lint. Run before every PR; CI runs it too.

Checks:
  1. every module directory solvers/*/src/<module>/ has a README.md
  2. every ADR has a Status line and is listed in docs/decisions/README.md
  3. every technique card is listed in kb/techniques/README.md
  4. relative markdown links resolve (outside code blocks)
  5. no tracked file larger than 1 MB
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")
errors: list[str] = []


def tracked_files():
    p = subprocess.run(["git", "ls-files"], cwd=ROOT, text=True, capture_output=True)
    if p.returncode == 0 and p.stdout.strip():
        return [ROOT / f for f in p.stdout.splitlines()]
    skip = {".git", ".collab", "build", "results"}
    return [f for f in ROOT.rglob("*") if f.is_file() and not (set(f.relative_to(ROOT).parts) & skip)]


def check_modules():
    for src in ROOT.glob("solvers/*/src"):
        for d in sorted(p for p in src.iterdir() if p.is_dir()):
            if not (d / "README.md").exists():
                errors.append(f"{d.relative_to(ROOT)}: module without README.md (template: docs/templates/module-readme.md)")


def check_adrs():
    idx = (ROOT / "docs/decisions/README.md").read_text()
    for f in sorted((ROOT / "docs/decisions").glob("ADR-*.md")):
        if "**Status:**" not in f.read_text():
            errors.append(f"{f.relative_to(ROOT)}: missing '**Status:**' line")
        if f.name not in idx:
            errors.append(f"{f.relative_to(ROOT)}: not listed in docs/decisions/README.md")


def check_cards():
    idx = (ROOT / "kb/techniques/README.md").read_text()
    for f in sorted((ROOT / "kb/techniques").glob("*.md")):
        if f.name in ("README.md", "TEMPLATE.md"):
            continue
        if f"({f.name})" not in idx:
            errors.append(f"{f.relative_to(ROOT)}: card not listed in kb/techniques/README.md index")


def check_links(files):
    for f in files:
        if f.suffix != ".md" or not f.exists() or f.relative_to(ROOT).parts[0] == "archive":
            continue                     # archive/ holds verbatim copies of old notes
        in_code = False
        for n, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if line.strip().startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            line = re.sub(r"`[^`]*`", "", line)
            for target in LINK.findall(line):
                if re.match(r"^(https?:|mailto:|#)", target):
                    continue
                path = target.split("#")[0]
                if path and not (f.parent / path).exists():
                    errors.append(f"{f.relative_to(ROOT)}:{n}: broken link -> {target}")


def check_sizes(files):
    for f in files:
        if f.exists() and f.stat().st_size > 1_000_000:
            errors.append(f"{f.relative_to(ROOT)}: {f.stat().st_size/1e6:.1f} MB tracked (limit 1 MB; use results/)")


def main():
    files = tracked_files()
    check_modules()
    check_adrs()
    check_cards()
    check_links(files)
    check_sizes(files)
    if errors:
        print("check_repo: FAILED")
        for e in errors:
            print("  - " + e)
        return 1
    print(f"check_repo: ok ({len(files)} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

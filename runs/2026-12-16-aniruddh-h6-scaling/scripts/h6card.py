#!/usr/bin/env python3
"""A-068 host6: the card's view of the final records under Aniruddh's HUMAN DECISION (relayed by orch at 01:42 UTC 16 Dec):
the card covers np 1, 2, 4, 8, 16, so its headline is x16 np 16. Each final record is copied with its np 18 point moved out of
'points' into 'h6_excluded' (kept whole, marked FAILED and excluded) and 'derived' recomputed by h6assemble's formula.
The full records (np 1-18) stay as they are. Usage: h6card.py FINAL_DIR CARD_DIR"""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from h6assemble import derived  # noqa: E402

KEEP = {1, 2, 4, 8, 16}
final, card = Path(sys.argv[1]), Path(sys.argv[2])
for rj in sorted(final.glob("*/record/record.json")):
    rec = json.loads(rj.read_text())
    keep = [p for p in rec["points"] if p["np"] in KEEP]
    out = [p for p in rec["points"] if p["np"] not in KEEP]
    rec["points"] = keep
    rec["h6_excluded"] = {"why": "np 18 excluded from the card by Aniruddh's decision (orch 01:42 UTC 16 Dec), after x16 np 18 and "
                                 "ours x4 np 18 FAILED rule (b); the card covers np 1-16, headline x16 np 16", "points": out}
    rec["derived"] = derived(keep)
    dst = card / rj.parent.parent.name / "record"
    dst.mkdir(parents=True, exist_ok=True)
    for f in rj.parent.iterdir():
        if f.name != "record.json":
            shutil.copy2(f, dst / f.name)
    (dst / "record.json").write_text(json.dumps(rec, indent=1))
    print(f"{rj.parent.parent.name}: kept np {[p['np'] for p in keep]}, excluded np {[p['np'] for p in out]}")

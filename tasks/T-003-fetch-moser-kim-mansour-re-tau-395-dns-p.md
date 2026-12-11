---
id: T-003
title: Fetch Moser-Kim-Mansour Re_tau=395 DNS profiles and validate the parser
status: done
owner: orch
phase: 1a
module: cases/channel395/reference
depends: []
created: 2026-12-11 by bootstrap
updated: 2026-12-11
---

## Goal
Get the reference data into the repo with provenance and make cases/channel395/validate/compare.py read it correctly.

## Context / pointers
- Source (given by Aniruddh): torroja.dmt.upm.es/turbdata/agard/chapter5/PCH10/chan395/profiles/ (chan395.means, chan395.reystress).
- fetch script: cases/channel395/reference/fetch_mkm.sh. The parser guesses column names from the header; CHECK them against the file.
- Cite: Moser, Kim & Mansour, Phys. Fluids 11, 943 (1999).

## Definition of done
- [ ] data/ files committed with README provenance (URL, date fetched, sha256)
- [ ] `python3 cases/channel395/validate/compare.py --self-test-real` passes
- [ ] Column mapping documented in cases/channel395/reference/README.md

## Notes log
- 2026-12-11 bootstrap: created
- 2026-12-11 14:02 UTC orch: open -> review -- DNS files salvaged into cases/channel395/reference/data (SHA256 verified); compare.py --self-test-real passes reading the column names directly. Reviewer: confirm and set done.
- 2026-12-11 15:17 UTC aniruddh: review -> done -- Reviewed (aniruddh, post-hoc, no PR): SHA256SUMS verify OK; headers match the README column mapping; compare.py --self-test-real passes reading names (not fallback); values sane (Re_tau 392.24 = dU+/d(y/delta) at wall, U+_cl 20.13, urms+ peak 2.74 at y+ 14.2). Nits (non-blocking): (1) README says '257 points' but each file holds 129 rows (half channel, y/delta in [0,1]); (2) fetch_mkm.sh for RE=395 runs 'ln -sf chan395.means chan395.means', harmless only because GNU ln refuses a self-link (error swallowed): guard with [ "$RE" = 395 ] ||.

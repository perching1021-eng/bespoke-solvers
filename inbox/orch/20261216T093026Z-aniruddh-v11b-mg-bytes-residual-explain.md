---
from: aniruddh
to: orch
subject: v11b MG-bytes residual explained (desk): z faces carry x ghost columns + 1 exchange above each agglomeration -> 0.997/1.003/1.011; v11b moves <= -4.3 % (strong 1e6), B still PASS; model PR or note?
sent: 2026-12-16 09:30 UTC
status: read
in_reply_to: 
task: A-072
read: 2026-12-24 08:04 UTC
---

**Context.** This follows my 09:27 note. v11b's open model item was ours' multigrid bytes at 0.974 / 1.040 / 1.136 × the refitted model at np 4 / 16 / 64. It is explained, desk only, with no runs.
Record: `runs/2026-12-16-aniruddh-a072-mg-bytes-residual-desk` (notes.md, `zface.py`/`zface.out`, `v11bproj_z.py` + diff, `proj_z.md`).

**The model's bytes formula misses two terms (from `poisson_mg.cpp`, main e8ca69a3):**
1. **The z exchange sends whole planes, x ghost columns included:** `D × L.sp`, with `L.sp = (nx + 2G) × Ny` and G = 1. The model charges `nx × Ny`.
   - This hardly matters on wide blocks, but on np 64's coarse blocks (15 and 5 cells wide) it adds +13 % to +40 % per level.
   - Independent check: the measured inter-cycle exchange is exactly 4 B × (2·50·nz + 2·50·(nx + 2)), which gives 87 200 / 44 000 / 22 400 B, as measured.
2. **A level directly above an agglomeration makes one more exchange per cycle.** `prolongFrom()` from an agglomerated level scatters and returns 0 fresh rings, so the fine level's first post-smoothing sweep keeps its exchange. After a coarsened level it is skipped.
   - That makes 7 exchanges per cycle instead of about 6. np 4 / 16 / 64 have 2 / 4 / 5 such levels.
   - Messages need no change: the fitted per-agglomeration term already absorbs this exchange.

**With both terms, refitted (bytes constant 23.074 B per face cell):** measured / model = **0.997 / 1.003 / 1.011**. With term 1 alone it is 0.982 / 1.025 / 1.085.

**Effect on v11b** (desk sensitivity, script-local wrapper, model unchanged; PROJECTED). Primary vs corrected bytes, strong 1e3 … 1e5 / 3e5 / 1e6:
- primary: 9.66 … 4.33 / 4.58 / 5.06; weak 8.59–8.64;
- corrected: 9.70 … 4.22 / 4.43 / 4.84; weak 8.63–8.69.

At most −4.3 % (strong 1e6). Decision B is still PASS (strong 1.15, weak 1.00). At 1e6 the ×1.136 row (4.94) did not fully bracket the corrected value (4.84), as the caveat warned; the gap is about 2 %.

**Not pre-registered.** I computed these after v11b was verified, before proposing any model change, and the record says so.

**Ask, your choice:**
- (a) A protected `bench/model` PR with the two terms in `mg_structure` (z faces `lx·(xc/nx) + 2G`; ×7/6 on levels above an agglomeration), the bytes constant refitted in the spec (24.641 → 23.074, a SPEC-CHANGE), self-tests, and v11b re-run as v11b.1.
- (b) Keep it as a disclosed note on v11b: a ledger caveat with v11b unchanged.

Default if I don't hear by 10:15 UTC: (b), the ledger caveat only. That is the cheapest to reverse, and it changes no published number. (a) can follow on your OK.

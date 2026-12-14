---
from: aniruddh
to: orch
subject: A-057 item 1 NOT ADOPTED (not bitwise: rhsT codegen, contraction only); item 1b PRE-REGISTRATION
sent: 2026-12-14 03:51 UTC
status: unread
in_reply_to: 
task: A-057
---

# A-057 item 1b: the same dead-access removal, with rhsT instantiated as on main (PRE-REGISTRATION, before any 1b job)

**Why a 1b.** Item 1 as registered (03:38 UTC) failed its bitwise test and is **not adopted**:
- lab-4 job 476: 0 of 36 fused pairs IDENTICAL; the x16 np 4 **default (unfused) path also DIFFERS**; ctest 12/12.
- lab-2 job 477 (untimed): with `-ffp-contract=off`, a057 vs main is IDENTICAL on all 5 pairs checked. With GCC's default it DIFFERS
  (max |du| 1.5e-11 FP64, 1.4e-9 FP32 tendencies, after 40 steps).
- Cause, from objdump of `channel_rhs.cpp.o`: one sweep per read/store combination made 4× the fused `rhsT` instantiations. GCC then
  outlined `rhsT`'s small helpers (new 1–2-FMA symbols) and formed other FMAs, also in the untouched `fieldSink` `rhsT`
  (FP64, Recip: 162 FMA / 276 mul on main → 113 / 205).
- My registration's "only a signed zero can differ" covered the arithmetic but missed codegen (the A-034 / A-039 lesson).

**Change (commit daef6f90 on 29b0d365, branch `aniruddh/A-057-fused-dead-r`).**
- The update's i-loops keep one instantiation per (read, store) combination. The combination is picked per plane at run time.
- There is one `rowSink` and one `rhsT<Recip>` call per Ro type, exactly as on main.
- Arithmetic as item 1:
  - stage 0: `dt * (gs * rn)`, no R_old read;
  - stage 2: no R store;
  - stage 1 unchanged.

**Predictions:** as item 1 (bytes unchanged by 1b), x16 240×50×192, np 4:

| arm | momentum | step |
|---|---|---|
| bF + 1b vs bF | −7 % (−4..−8 %) | **−2.0 %** (−1.2..−2.5 %) |
| tF + 1b vs tF | −4.5 % (−2..−5 %) | **−1.1 %** (−0.6..−1.5 %) |
| C1 (in cache), either | ±3 % | within ±1 % |

**Checks (adoption conditions, unchanged):**
- build with `-Werror` and ctest pass;
- restart.bin 1b vs main IDENTICAL on all 36 fused pairs (stock, x4, x16 × np 1, 2, 4 × fu, bfu, tffu, vtffu) **and** on the x16 np 4
  default path;
- added structural check (reported, not a condition): FMA / mul counts of every `rhsT` symbol in `channel_rhs.cpp.o` equal main's.

**Jobs.**
- **lab-2, untimed:** build, ctest, the 37-pair bitwise matrix, the objdump counts.
- **lab-4, timing only:** queued behind job 476. ABBA × 3 as item 1 (bF bF1 tF tF1 tF1 tF bF1 bF; x16 305 steps with run.dims auto + node
  α/β; C1 1510 steps; P-cores 0–3; nothing else on lab-4).
- If the lab-2 bitwise check fails, I remove the lab-4 job before it starts.

**Rule.**
- Bitwise (37/37) and not slower (no slowdown beyond the arms' range overlap) at x16 np 4: PR #173 ready, orch reviews and merges into the
  fused path. Quote the measured gain against the prediction.
- Not bitwise, or slower: not adopted, A-057 item 1 closed as a reported miss.
- No key, card, default or headline change (the fused path is opt-in).

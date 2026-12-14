# a057b-check-m2: A-057 item 1b is bitwise identical to main (lab-2 job 478, untimed)

**Pre-registration:** `prereg-item1b.md`, sent to orch 2026-12-14 03:51 UTC, before the job. Script `478-X-a057b-check-m2.sh`.

**Commits:** branch `aniruddh/A-057-fused-dead-r` daef6f90 (item 1b, on 29b0d365) vs main e3eb59a8.

**Build:** both with GCC's default contraction and `-Werror`. `commit-ctest-syms.txt` holds the commits, grid md5s, ctest and the
symbol counts.

**Change under test:**
- on the opt-in fused RK stage, R_old is not read at stage 0 (ζ = 0) and R is not stored at the last stage;
- the read/store variant is picked per plane at run time;
- `rhsT` is instantiated as on main.
- Item 1 as first built (29b0d365) was not bitwise: `a057-item1-check-m4`, diagnosis `a057-item1-diag-m2`.

## Results
- ctest **12/12** pass.
- **Bitwise: 36 of 36 fused pairs IDENTICAL** (restart.bin after 40 steps from laminar, v7 keys):
  - grids: stock 40×50×48, x4 80×50×96, x16 160×50×192;
  - np 1, 2, 4;
  - key sets: fu, bfu (+ both reciprocal keys), tffu (+ FP32 tendencies), vtffu.
- **x16 np 4 default (unfused) path: IDENTICAL.**
- Structural check: the FMA / mul instruction counts of every `rhsT` symbol in `channel_rhs.cpp.o` are the **same as main's** (7
  symbols). The branch has 6 more symbols: the update variants, which are separate functions.
- Double-checks:
  - both worktrees at the stated commits;
  - every run completed (no run rc lines; x16 restart.bin 49,152,000 B = 1.536 M cells × 4 fields × 8 B);
  - the fused path is logged as active in the runs.

**Verdict:** the bitwise condition of the registration is **met**. Adoption also needs the timing (lab-4 job 479, record
`a057b-time-m4`): not slower at x16 np 4.

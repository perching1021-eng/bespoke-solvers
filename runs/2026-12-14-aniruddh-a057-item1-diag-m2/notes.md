# a057-item1-diag-m2: why A-057 item 1 (as first built) is not bitwise

**Machine:** lab-2, untimed (job 477, 2026-12-14 03:48–03:49 UTC). Script `477-X-a057-diag-m2.sh`, comparer `cmpbin.py`, log `job477.log`.

**Commits:**
- branch `aniruddh/A-057-fused-dead-r` 29b0d365 (item 1 as pre-registered 03:38 UTC);
- main e3eb59a8.

**Question.** Lab-4 job 476 (record `a057-item1-check-m4`) found restart.bin a057 vs main DIFFERS on all 36 fused pairs and on the
unfused default path. Is the difference only FMA contraction?

**Method.**
- Builds: both commits, with `-ffp-contract=off` and with `-ffp-contract=fast` (GCC's C++ default).
- Runs: 40 steps from laminar (v7 keys) on 5 fused pairs: stock np 1 fu, stock np 4 fu, stock np 4 tffu, x16 160×50×192 np 4 bfu and
  tffu. Then `cmp` of restart.bin, and `cmpbin.py` (value by value: bit, signed-zero, NaN and value differences).
- objdump of `channel_rhs.cpp.o`: FMA and mul instructions per function.

**Results.**
- **contract=off: IDENTICAL on all 5 pairs.**
- **contract=fast: DIFFERS on all 5.** These are real value differences in every cell, not signed zeros. After 40 steps:
  - max |du| 1.46e-11 (stock np 1 fu), 1.50e-11 (x16 bfu);
  - 1.39e-9 / 1.44e-9 with FP32 tendencies.
- The objdump explains it:
  - main has 4 fused `rhsT` instantiations (Recip × Ro type). The item-1 commit has 16 (4 read/store combinations × 4; 15 separate symbols, one inlined into `fusedStage`).
  - GCC then outlined `rhsT`'s small helpers, which appear as new 1–2-FMA symbols, and formed other FMAs.
  - That includes the **unfused** `fieldSink` instantiations, whose source did not change. FP64 Recip `rhsT`: 162 FMA / 276 mul on main
    → 113 / 205 on the branch. FP32 Recip: 270 / 460 → 177 / 325.
  - The update loops themselves contract as expected (FP64 read+store variant 20 / 26 on both).

**Conclusion.**
- The arithmetic change is exact, as `-ffp-contract=off` shows. The non-bitwise result comes from codegen: more template instantiations in
  the translation unit changed GCC's inlining and so its FMA contraction. It also touched the default path, so the change is not adoptable
  as built.
- Item 1b (daef6f90, pre-registered 03:51 UTC) picks the variant per plane at run time and keeps main's `rhsT` instantiations.
- Lesson: a bitwise claim must cover codegen, not only arithmetic. Under GCC's default contraction, any change to a translation unit's
  inlining (here, template instantiation count) can move FMAs in code whose source did not change. Check the default path too, as job
  476 did.

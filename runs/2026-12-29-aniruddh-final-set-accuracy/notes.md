# Final settings for GRI against the tight run: accuracy, species, elements, ignition

The version proposed for the freeze: two stages, cells below 800 K keep their rates up to 16 times longer (A-076), 32-bit transport stages (A-077), **no** kept matrices. Built with `-Werror` from 9a0c906c (A-076) and 8a6f412f (A-076 + A-077) on host6.
Accuracy only, no timing. **Not compared with the OpenFOAM reference, and no run on 400x160 with GRI:** those are scored runs, which wait for the freeze.
Tight run: our solver with relative tolerance 1e-4, every cell integrated in every step, same mesh and time steps rule. Errors are rms over range on the solver's own mesh. Output: `raw/final-set.txt`, script `raw/fin76.sh`.

## GRI, final version (A-076 + A-077)
| | 0.1 s | 0.2 s | 0.3 s | 0.5 s |
|---|---|---|---|---|
| largest gated, 100x40, 1 rank | 2.1e-4 (heat) | 2.4e-4 (OH) | 2.4e-4 (OH) | 1.1e-4 (heat) |
| largest gated, 200x80, 1 rank | 1.4e-4 (CO) | 2.7e-4 (OH) | 2.0e-4 (CO) | 1.7e-4 (heat) |
| largest gated, 200x80, 4 ranks | 1.4e-4 (CO) | 2.7e-4 (OH) | 2.0e-4 (CO) | 1.7e-4 (heat) |
| species over 1 % / 10 %, 100x40 | 10/1 | 8/1 | 9/1 | 9/1 |
| species over 1 % / 10 %, 200x80, 1 rank | 8/0 | 4/0 | 4/0 | 4/0 |
| species over 1 % / 10 %, 200x80, 4 ranks | 8/0 | 4/0 | 5/0 | 5/0 |
| *TDAC tutorial, 100x40, against OpenFOAM's own solution without TDAC* | *26/3* | *13/3* | *13/3* | *13/3* |

- **Limit for the set: 1e-3. Reached: 2.7e-4.** The species over 10 % is CH2CHO (up to 21 % on 100x40, 8 % on 200x80).
- A-076 without 32-bit transport: at most 2.6e-4, the same species.
- **Element totals**, largest error over all steps: 200x80 C 0.021, H 0.007, N 0.174, O 0.006 % (limit 0.2 %), the same on 1 and 4 ranks. 100x40: C 0.034, H 0.011, O 0.006 %, N 0.36 % in the first 0.2 ms, as before the speed-ups; 100x40 is not a scored mesh.
- **Slow ignition** (`tools/slow_ignition.py`), change of the ignition time against integrating every cell: +1.7e-4, +7.9e-6, +1.1e-5, +6.2e-6 at 1400, 1300, 1250, 1200 K (limit 1e-3).
- `ctest` 3 of 3 for both versions.

## One reaction
Settings: `config/one-reaction.ini` alone. Four stages, relative tolerance 1e-4, nothing kept (`keep_rate = 0`, `keep_cold = 1`). The 32-bit transport is part of the code and always on. Against main (cad64e41), 100x40 and 200x80, 1 rank:

| | 0.1 s | 0.2 s | 0.3 s | 0.5 s |
|---|---|---|---|---|
| A-076 | 0 | 0 | 0 | 0 |
| A-076 + A-077, largest rms over all fields | 1.8e-8 | 2.5e-9 | 2.3e-10 | 2.3e-11 |
| A-076 + A-077, largest single cell | 2.2e-7 | 2.9e-8 | 2.6e-9 | 2.6e-10 |

On 400x160 the effect of 32 bits was at most 4.3e-7 from 0.1 s on (record `a077-transport-32bit`, the same transport code).

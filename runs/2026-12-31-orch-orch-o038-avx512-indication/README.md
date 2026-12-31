# O-038 on AVX-512: 32-bit chemistry matrix and wider batches, an indication

- **What:** branch `apratim/O-038-chem32` (806b259a), four builds, GRI on 100x40 to 0.02 s (83 steps), one rank, versions in turn, three rounds.
- **Machine:** a virtual machine with 2 cores of a Sapphire Rapids Xeon, 8 doubles per vector, GCC 13.3. Not idle by any test, short runs, only the start of the flame. **An indication, not a claim, and not the timing that decides.**
- **Unit tests:** all pass in 64 and 32 bits.

| build | matrix | cells per batch | chemistry [s], three runs | median |
|---|---|---|---|---|
| as frozen | 64 bits | 8 | 3.36, 3.35, 3.24 | 3.35 |
| `CF2D_LANES=16` | 64 bits | 16 | 3.22, 3.15, 3.15 | 3.15 |
| branch | 32 bits | 16 | 2.68, 2.59, 2.62 | 2.62 |
| branch, `CF2D_LANES=16` | 32 bits | 32 | 2.54, 2.51, 2.54 | 2.54 |

At equal batches of 16, 32 bits take 17 % off the kernel. The wider batch alone takes 6 % off, as expected much less than on a laptop with 2 doubles per vector. Steps and largest mass error are the same in all runs.
`raw/` holds the log of the last round of each build; the times of the first two rounds were read from the screen.

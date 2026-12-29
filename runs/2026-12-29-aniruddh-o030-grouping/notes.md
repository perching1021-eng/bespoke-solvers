# How many chemistry integrations would be left if similar cells were integrated once (O-030)

A count on saved chemistry inputs of our solver (GRI), not a scheme that ran in the flow solver and not a timing. Done on 29 Dec, 08:40 to 08:51 UTC, on host6; two stages (`chem_stages = 2`), relative tolerance 1e-2, `keep_rate = 1`,
before `keep_lu` and `keep_cold`. Script and output: `raw/`.

**Input:** all cells that the solver integrates in the step at that time: composition, enthalpy, and the transport source that the chemistry gets.
**Grouping:** greedy. The hottest cell left represents all cells within one tolerance of it in every species and enthalpy, and in source times step.
**Mirror images are taken out first** (cells equal to 1e-3 tolerances): the case is symmetric, and OpenFOAM could use that with one setting, so it would not be our gain (rule of O-030).

| mesh | time | cells integrated | without mirror images | groups | groups / cells |
|---|---|---|---|---|---|
| 100x40 | 0.02 s | 3876 | 1938 | 1785 | 92 % |
| | 0.05 s | 3230 | 1615 | 1486 | 92 % |
| | 0.1 s | 2012 | 1006 | 714 | 71 % |
| | 0.2 s | 366 | 333 | 259 | 78 % |
| | 0.3 s | 130 | 128 | 112 | 88 % |
| 200x80 | 0.02 s | 14858 | 7429 | 6665 | 90 % |
| | 0.05 s | 12097 | 7196 | 5144 | 71 % |
| | 0.1 s | 4635 | 3337 | 1698 | 51 % |

200x80 has no count at 0.2 s and later: the run had been stopped before.

**Reading.** About three quarters of the kernel's time falls in the first 0.1 s, and there 51 to 92 % of the integrations stay. Later few cells are integrated at all, because their rates are kept. The search for groups, and sending cells between ranks to
find them, are not counted. With a wider distance (4 tolerances) 27 to 71 % stay on 200x80, but then the grouping error is several times the integration error.

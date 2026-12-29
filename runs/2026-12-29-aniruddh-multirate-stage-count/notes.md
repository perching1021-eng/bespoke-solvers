# How many transport stages the cells of the GRI flame need by themselves

First check of the card `multirate-transport-stages`. An estimate from temperature snapshots of one run (200x80, final set of speed-ups), not a test of any scheme and not a timing.
Stages of a region: $11\sqrt{D/D_{max}}$, at least 3, with $D \propto \mu(T)\,T$ (Sutherland, molar mass taken constant) and $D_{max}$ the largest value in the domain. 11 is the mean over a run on this mesh (record `o029-two-stages`).

| mean stages over the global number | 0.02 s | 0.05 s | 0.1 s | 0.2 to 0.5 s |
|---|---|---|---|---|
| every cell its own | 0.65 | 0.52 | 0.46 | 0.46 |
| tiles of 10x10 cells | 0.69 | 0.55 | 0.50 | 0.49 |
| strips of 10 columns | 0.72 | 0.56 | 0.50 | 0.50 |

The card drops the idea above 0.70. It stays. Strips of columns do as well as tiles, because the flame stands across $x$; that makes the interfaces simple.
Not counted: convection, the cost of the interfaces, and the load balance between ranks.

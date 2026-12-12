| np | variant | grid | step ms/step | poisson_solve ms/step | momentum ms/step |
|---|---|---|---|---|---|
| 1 | dbl | 1x1x1 | 1697.1 (1696.7–1697.8) | 550.5 (550.2–553.2) | 856.4 (855.0–856.5) |
| 1 | mix | 1x1x1 | 1554.5 (1552.6–1555.3) | 414.2 (414.0–415.2) | 856.3 (854.8–856.6) |
| 4 | fft | 1x1x4 | 651.5 (651.4–654.2) | 247.8 (247.2–250.1) | 265.5 (265.3–265.5) |
| 4 | dbl | 2x1x2 | 845.1 (840.3–845.6) | 439.6 (434.7–440.0) | 261.8 (261.7–261.8) |
| 4 | mix | 2x1x2 | 677.5 (674.7–694.1) | 272.3 (269.1–288.4) | 261.6 (261.4–261.9) |

Ratios:
- np 1: mixed / double: solve 0.752, step 0.916
- np 4: mixed / double: solve 0.619, step 0.802
- np 4: F = MG / FFT solve: double 1.77, mixed 1.10; step MG / FFT: double 1.297, mixed 1.040
- solve np 1 -> np 4 speedup, dbl: 1.25x
- solve np 1 -> np 4 speedup, mix: 1.52x

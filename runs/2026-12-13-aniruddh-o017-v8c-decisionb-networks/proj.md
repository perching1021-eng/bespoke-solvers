| precision | network | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|---|
| mixed (v8c, sized blocks) | injection | strong | 1.41c | 1.37c | 1.06c | 1.20c | 1.14b | 1.43b | 1.84l |
| mixed (v8c, sized blocks) | injection | weak | 1.36c | 1.36c | 1.36c | 1.36c | 1.37c | 1.37c | 1.37c |
| mixed (v8c, sized blocks) | bisection | strong | 1.41c | 1.37c | 1.06c | 1.20c | 1.14b | 1.43b | 1.84l |
| mixed (v8c, sized blocks) | bisection | weak | 1.36c | 1.36c | 1.36c | 1.36c | 1.37c | 1.37c | 1.37c |
| FP64 (v8b calibration, 4x1x1 stock/x4) | injection | strong | 1.10c | 1.09c | 0.86c | 0.91c | 0.97b | 1.30b | 1.78l |
| FP64 (v8b calibration, 4x1x1 stock/x4) | injection | weak | 1.08c | 1.08c | 1.08c | 1.09c | 1.09c | 1.09c | 1.09c |
| FP64 (v8b calibration, 4x1x1 stock/x4) | bisection | strong | 1.10c | 1.09c | 0.86c | 0.91c | 0.97b | 1.30b | 1.78l |
| FP64 (v8b calibration, 4x1x1 stock/x4) | bisection | weak | 1.08c | 1.08c | 1.08c | 1.09c | 1.09c | 1.09c | 1.09c |

(ratio R = pimpleFoam / ours cost per unit simulated time, PROJECTED, networks ASSUMED; suffix: dominant term of ours, c compute, l latency, b bandwidth)

Decision B (Aniruddh, 13 Dec): (1) R(1e6) >= 1, (2) R(1e6)/R(1e5) >= 0.85, on both networks, weak and strong.

| precision | network | kind | R(1e6) | (1) R(1e6) >= 1 | R(1e6)/R(1e5) | (2) >= 0.85 | verdict |
|---|---|---|---|---|---|---|---|
| mixed (v8c, sized blocks) | injection | strong | 1.84 | PASS | 1.62 | PASS | PASS |
| mixed (v8c, sized blocks) | injection | weak | 1.37 | PASS | 1.00 | PASS | PASS |
| mixed (v8c, sized blocks) | bisection | strong | 1.84 | PASS | 1.62 | PASS | PASS |
| mixed (v8c, sized blocks) | bisection | weak | 1.37 | PASS | 1.00 | PASS | PASS |
| FP64 (v8b calibration, 4x1x1 stock/x4) | injection | strong | 1.78 | PASS | 1.82 | PASS | PASS |
| FP64 (v8b calibration, 4x1x1 stock/x4) | injection | weak | 1.09 | PASS | 1.00 | PASS | PASS |
| FP64 (v8b calibration, 4x1x1 stock/x4) | bisection | strong | 1.78 | PASS | 1.82 | PASS | PASS |
| FP64 (v8b calibration, 4x1x1 stock/x4) | bisection | weak | 1.09 | PASS | 1.00 | PASS | PASS |

bisection rows identical to injection rows: True (the bisection factor charges all-to-all bytes only; the multigrid route has no all-to-all, and pimpleFoam's geometry has none: True)
control (FFT layout of v7, all-to-all transposes), strong: injection 0.77 / 0.65 / 0.44 / 0.41 / 0.31 / 0.24 / nan; bisection 0.75 / 0.58 / 0.36 / 0.31 / 0.23 / 0.20 / nan
control (FFT layout of v7, all-to-all transposes), weak: injection 0.70 / 0.64 / 0.59 / 0.53 / 0.45 / 0.37 / 0.28; bisection 0.69 / 0.57 / 0.46 / 0.37 / 0.28 / 0.21 / 0.15

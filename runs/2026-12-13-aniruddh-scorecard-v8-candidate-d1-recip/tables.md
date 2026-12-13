| q | bar | B.1 ε + 2σ | B.3b(a) change / tol | 590 ε + 2σ |
|---|---|---|---|---|
| $U^+$ | 0.1150 | 0.0385 PASS | −0.0153 / 0.0057 PASS | 0.0458 PASS |
| $u'^+$ | 0.1888 | 0.0500 PASS | −0.0189 / 0.0275 PASS | 0.0631 PASS |
| $v'^+$ | 0.1961 | 0.0904 PASS | −0.0308 / 0.0205 PASS | 0.0523 PASS |
| $w'^+$ | 0.1447 | 0.0851 PASS | −0.0207 / 0.0297 PASS | 0.0821 PASS |
| $-\overline{u'v'}^+$ | 0.0823 | 0.0305 PASS | −0.0081 / 0.0106 PASS | 0.0324 PASS |

D1-395b: Re_τ 394.5, window-mean dt 0.22868, mesh 60x50x48, momentum_reciprocal true; D1-395r: Re_τ 388.6, window-mean dt 0.15306, mesh 90x76x72, momentum_reciprocal true; D1-590: Re_τ 612.5, window-mean dt 0.08386, mesh 90x76x72, momentum_reciprocal true

verdict lines:
  Re_tau: ours 394.5, OF 345.1, |err| 0.5 <= 53.9  PASS
  averaging window: 22.714842807243013 >= 15 eddy turnovers  PASS
  config diff main vs holdout_chan590: 8 keys differ, disallowed: none  PASS
  smallest refinement factor over x, y, z: 1.5 (>= 1.5)  PASS
  config diff scorecard run vs refined run: 7 keys differ, disallowed: none  PASS

| size, np | d1 ms measured / predicted | lab-4 ms measured / predicted | speedup d1 (band) | speedup lab-4 (band) | quality d1 / lab-4 |
|---|---|---|---|---|---|
| stock 1 | 13.33 / 16.57 | 13.32 / 16.57 | 6.10 (4.47–5.47, ABOVE) | 6.06 (4.44–5.43, ABOVE) | ok / ok |
| stock 2 | 7.68 / 9.17 | 7.26 / 9.14 | 6.21 (4.75–5.81, ABOVE) | 6.49 (4.71–5.76, ABOVE) | ok / ok |
| stock 4 | 5.02 / 5.97 | 4.35 / 5.41 | 6.66 (5.12–6.25, ABOVE) | 7.37 (5.41–6.61, ABOVE) | ok / ok |
| x4 1 | 54.01 / 63.78 | 53.63 / 63.81 | 6.98 (5.39–6.59, ABOVE) | 7.00 (5.37–6.57, ABOVE) | ok / ok |
| x4 2 | 32.12 / 34.62 | 30.80 / 34.28 | 8.00 (6.77–8.28, in) | 8.25 (6.77–8.27, in) | ok / ok |
| x4 4 | 23.44 / 22.34 | 22.43 / 20.68 | 8.08 (7.74–9.46, in) | 8.34 (8.26–10.09, in) | ok / ok |
| x16 1 | 222.90 / 260.80 | 222.90 / 260.93 | 8.23 (6.42–7.85, ABOVE) | 7.90 (6.16–7.52, ABOVE) | ok / ok |
| x16 2 | 145.80 / 151.85 | 144.00 / 150.79 | 9.49 (8.31–10.16, in) | 9.55 (8.33–10.18, in) | ok / ok |
| x16 4 | 115.00 / 103.55 | 113.20 / 99.36 | 9.58 (9.71–11.86, BELOW) | 9.66 (10.05–12.28, BELOW) | ok / ok |

headline (x16, max common np) speedup per machine: aniruddh-lab-12900k: 9.58x, aniruddh-lab-12900k-4: 9.66x
replication: PASS (2 machines, disagreement 1%, limit 25%)
== VERDICT ==
accuracy PASS | holdout PASS | refinement PASS | perf+replication PASS
CLAIMABLE: measured speedup (headline size) = aniruddh-lab-12900k: 9.58x, aniruddh-lab-12900k-4: 9.66x
decomp aniruddh-lab-12900k: c_OF 1003 ns, c_ours 49.9 ns, ratio 20.10, x 1/2.40 = 8.38, x dt 0.228683/0.2 = 9.58 (card 9.58)
decomp aniruddh-lab-12900k-4: c_OF 997 ns, c_ours 49.1 ns, ratio 20.29, x 1/2.40 = 8.45, x dt 0.228683/0.2 = 9.66 (card 9.66)

| size, np | momentum share d1 / lab-4 | poisson share d1 / lab-4 | sgs share d1 / lab-4 | repeats d1 / lab-4 |
|---|---|---|---|---|
| stock 1 | 0.245 / 0.245 | 0.613 / 0.613 | 0.076 / 0.076 | 5 / 5 |
| stock 2 | 0.228 / 0.226 | 0.626 / 0.629 | 0.069 / 0.069 | 5 / 5 |
| stock 4 | 0.194 / 0.196 | 0.659 / 0.654 | 0.060 / 0.060 | 5 / 5 |
| x4 1 | 0.256 / 0.256 | 0.611 / 0.610 | 0.074 / 0.075 | 5 / 5 |
| x4 2 | 0.255 / 0.258 | 0.615 / 0.613 | 0.065 / 0.065 | 5 / 5 |
| x4 4 | 0.289 / 0.300 | 0.585 / 0.575 | 0.049 / 0.046 | 5 / 5 |
| x16 1 | 0.279 / 0.278 | 0.592 / 0.592 | 0.072 / 0.072 | 5 / 5 |
| x16 2 | 0.301 / 0.304 | 0.580 / 0.576 | 0.056 / 0.056 | 5 / 5 |
| x16 4 | 0.348 / 0.357 | 0.537 / 0.530 | 0.039 / 0.037 | 5 / 5 |

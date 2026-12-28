### one-k0
CHEMISTRY cells integrated 100.0 %; steps per integrated cell 1.35, rejected 0.01, idle lanes 0.6 %; 1.70 us per cell step; slowest rank over mean 1.00
END steps 1772 ranks 1 (1 x 1) wall 26.674 s; slowest rank: chemistry 16.300 scalars 4.737 momentum 1.799 pressure 3.568; output 0.222; per step: stages 7.1 iterations 5.0
### one-k0.3
CHEMISTRY cells integrated 60.7 %; steps per integrated cell 1.57, rejected 0.01, idle lanes 1.2 %; 1.96 us per cell step; slowest rank over mean 1.00
END steps 1772 ranks 1 (1 x 1) wall 25.557 s; slowest rank: chemistry 13.336 scalars 4.984 momentum 2.064 pressure 4.877; output 0.221; per step: stages 7.1 iterations 6.3
### one-k1
CHEMISTRY cells integrated 50.8 %; steps per integrated cell 1.69, rejected 0.02, idle lanes 1.4 %; 1.98 us per cell step; slowest rank over mean 1.00
END steps 1772 ranks 1 (1 x 1) wall 25.162 s; slowest rank: chemistry 12.134 scalars 5.188 momentum 2.093 pressure 5.434; output 0.262; per step: stages 7.1 iterations 7.1
### gk1
CHEMISTRY cells integrated 40.3 %; steps per integrated cell 2.42, rejected 0.05, idle lanes 1.4 %; 51.83 us per cell step; slowest rank over mean 2.53
END steps 1691 ranks 4 (4 x 1) wall 485.905 s; slowest rank: chemistry 220.399 scalars 240.627 momentum 28.591 pressure 189.889; output 1.003; per step: stages 7.1 iterations 7.5
### gb1
CHEMISTRY cells integrated 40.3 %; steps per integrated cell 2.42, rejected 0.05, idle lanes 4.8 %; 66.33 us per cell step; kernel 115.9 s on the slowest rank, 1.04 times the mean
END steps 1691 ranks 4 (4 x 1) wall 350.755 s; slowest rank: chemistry 197.339 scalars 78.727 momentum 21.512 pressure 92.642; output 1.318; per step: stages 7.1 iterations 7.5
### gb-fine
CHEMISTRY cells integrated 100.0 %; steps per integrated cell 1.33, rejected 0.00, idle lanes 1.9 %; 42.33 us per cell step; kernel 202.9 s on the slowest rank, 1.08 times the mean
END steps 3341 ranks 4 (4 x 1) wall 229.648 s; slowest rank: chemistry 216.150 scalars 22.067 momentum 0.776 pressure 1.722; output 0.579; per step: stages 5.1 iterations 5.2
### gri1 (no rate reuse, 8 ranks)
END steps 1691 ranks 8 (4 x 2) wall 191.811 s; slowest rank: chemistry 103.732 scalars 98.084 momentum 11.269 pressure 49.261; output 0.810; per step: stages 7.1 iterations 5.0

## reference: one-k0

### t = 0.02 s
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| one-k0 | 100x40 | 1868.77 | 158.04 | 10.90 | ref | ref | ref | ref | ref | ref | ref |
| one-k0.3 | 100x40 | 1868.77 | 158.04 | 10.90 | 1.42e-14 (6.3e-13) | 4.76e-15 (1.0e-13) | 6.94e-14 (4.3e-12) | 1.30e-14 (2.0e-13) | 7.95e-14 (2.5e-12) | 1.58e-14 (3.8e-13) | 1.49e-14 (3.5e-13) |
| one-k1 | 100x40 | 1868.77 | 158.04 | 10.90 | 1.42e-14 (6.3e-13) | 1.74e-14 (1.0e-12) | 1.54e-13 (4.3e-12) | 1.23e-13 (2.0e-12) | 1.50e-13 (2.5e-12) | 2.16e-14 (3.8e-13) | 8.25e-14 (3.5e-12) |

### t = 0.05 s
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| one-k0 | 100x40 | 1846.70 | 1306.56 | 11.90 | ref | ref | ref | ref | ref | ref | ref |
| one-k0.3 | 100x40 | 1846.70 | 1306.56 | 11.90 | 1.02e-14 (6.4e-13) | 2.24e-14 (1.0e-12) | 2.87e-17 (4.3e-16) | 5.03e-15 (1.6e-13) | 4.36e-15 (1.9e-13) | 9.98e-14 (4.4e-12) | 4.13e-15 (1.8e-13) |
| one-k1 | 100x40 | 1846.70 | 1306.56 | 11.90 | 2.04e-14 (6.4e-13) | 2.74e-14 (1.0e-12) | 1.04e-16 (4.3e-16) | 3.71e-14 (1.6e-12) | 6.18e-14 (1.9e-12) | 7.23e-14 (4.4e-12) | 4.11e-14 (1.8e-12) |

### t = 0.1 s
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| one-k0 | 100x40 | 2054.78 | 2199.53 | 11.70 | ref | ref | ref | ref | ref | ref | ref |
| one-k0.3 | 100x40 | 2054.78 | 2199.53 | 11.70 | 8.98e-15 (5.7e-13) | 1.58e-14 (1.0e-12) | 6.87e-14 (4.3e-12) | 1.21e-14 (7.6e-13) | 1.48e-17 (9.3e-16) | 1.30e-14 (3.4e-13) | 3.32e-15 (1.4e-13) |
| one-k1 | 100x40 | 2054.78 | 2199.53 | 11.70 | 0.00e+00 (0.0e+00) | 1.58e-14 (1.0e-12) | 7.16e-17 (4.3e-15) | 2.10e-14 (7.6e-13) | 2.57e-17 (9.3e-16) | 1.84e-14 (3.4e-13) | 3.34e-15 (1.4e-13) |

### t = 0.2 s
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| one-k0 | 100x40 | 2111.05 | 2366.62 | 11.50 | ref | ref | ref | ref | ref | ref | ref |
| one-k0.3 | 100x40 | 2111.05 | 2366.62 | 11.50 | 2.38e-12 (5.5e-11) | 3.23e-13 (3.6e-12) | 2.39e-12 (6.2e-11) | 2.54e-12 (6.7e-11) | 2.53e-12 (6.6e-11) | 1.27e-12 (1.3e-11) | 6.97e-13 (7.0e-12) |
| one-k1 | 100x40 | 2111.05 | 2366.62 | 11.50 | 1.16e-10 (7.5e-10) | 1.77e-11 (4.9e-11) | 1.72e-10 (1.2e-09) | 1.84e-10 (1.2e-09) | 1.84e-10 (1.2e-09) | 3.80e-10 (2.7e-09) | 2.98e-10 (1.7e-09) |

### t = 0.5 s
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| one-k0 | 100x40 | 2112.29 | 2369.57 | 11.50 | ref | ref | ref | ref | ref | ref | ref |
| one-k0.3 | 100x40 | 2112.29 | 2369.57 | 11.50 | 2.64e-08 (2.6e-07) | 5.29e-09 (1.6e-08) | 3.06e-08 (3.5e-07) | 3.29e-08 (3.7e-07) | 3.29e-08 (3.7e-07) | 1.49e-07 (5.8e-07) | 1.44e-07 (5.7e-07) |
| one-k1 | 100x40 | 2112.29 | 2369.57 | 11.50 | 2.20e-07 (1.2e-06) | 5.68e-08 (1.3e-07) | 2.29e-07 (1.7e-06) | 2.50e-07 (1.8e-06) | 2.50e-07 (1.8e-06) | 1.95e-07 (8.5e-07) | 7.02e-08 (4.7e-07) |

## reference: ../o026/gri1

### t = 0.02 s
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gri1 | 100x40 | 1844.49 | 102.26 | 10.90 | ref | ref | ref | ref | ref | ref | ref |
| gk1 | 100x40 | 1844.49 | 102.26 | 10.90 | 5.21e-10 (1.7e-09) | 1.12e-10 (7.5e-10) | 1.19e-10 (5.7e-10) | 3.04e-09 (1.3e-08) | 2.13e-09 (1.7e-08) | 4.68e-10 (1.2e-09) | 4.80e-10 (1.5e-09) |

### t = 0.05 s
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gri1 | 100x40 | 1761.81 | 1200.66 | 11.90 | ref | ref | ref | ref | ref | ref | ref |
| gk1 | 100x40 | 1761.81 | 1200.66 | 11.90 | 2.64e-10 (4.9e-09) | 1.29e-10 (3.3e-10) | 1.58e-10 (6.6e-10) | 3.34e-10 (1.1e-09) | 3.52e-10 (1.3e-09) | 1.90e-09 (2.0e-08) | 1.22e-09 (7.8e-09) |

### t = 0.1 s
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gri1 | 100x40 | 1915.29 | 1988.31 | 11.50 | ref | ref | ref | ref | ref | ref | ref |
| gk1 | 100x40 | 1915.29 | 1988.31 | 11.50 | 1.14e-10 (2.7e-10) | 7.15e-11 (1.9e-10) | 1.08e-10 (4.2e-10) | 1.25e-10 (4.7e-10) | 1.37e-10 (4.2e-10) | 6.00e-11 (1.3e-10) | 2.01e-11 (7.0e-11) |

### t = 0.2 s
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gri1 | 100x40 | 1951.79 | 2135.80 | 11.30 | ref | ref | ref | ref | ref | ref | ref |
| gk1 | 100x40 | 1951.79 | 2135.80 | 11.30 | 4.74e-08 (2.0e-07) | 1.61e-08 (9.3e-08) | 1.53e-08 (6.0e-08) | 3.75e-08 (2.6e-07) | 2.10e-08 (1.2e-07) | 1.40e-07 (9.4e-07) | 9.42e-08 (4.2e-07) |

### t = 0.5 s
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gri1 | 100x40 | 1952.02 | 2139.22 | 11.30 | ref | ref | ref | ref | ref | ref | ref |
| gk1 | 100x40 | 1952.02 | 2139.22 | 11.30 | 5.75e-07 (3.2e-06) | 1.72e-07 (7.4e-07) | 4.34e-07 (4.3e-06) | 9.13e-07 (6.4e-06) | 5.16e-07 (3.5e-06) | 3.70e-07 (2.5e-06) | 1.05e-07 (6.6e-07) |

## reference: gk1

### t = 0.02 s
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gk1 | 100x40 | 1844.49 | 102.26 | 10.90 | ref | ref | ref | ref | ref | ref | ref |
| gb1 | 100x40 | 1844.49 | 102.26 | 10.90 | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) |

### t = 0.05 s
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gk1 | 100x40 | 1761.81 | 1200.66 | 11.90 | ref | ref | ref | ref | ref | ref | ref |
| gb1 | 100x40 | 1761.81 | 1200.66 | 11.90 | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) |

### t = 0.1 s
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gk1 | 100x40 | 1915.29 | 1988.31 | 11.50 | ref | ref | ref | ref | ref | ref | ref |
| gb1 | 100x40 | 1915.29 | 1988.31 | 11.50 | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) |

### t = 0.2 s
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gk1 | 100x40 | 1951.79 | 2135.80 | 11.30 | ref | ref | ref | ref | ref | ref | ref |
| gb1 | 100x40 | 1951.79 | 2135.80 | 11.30 | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) |

### t = 0.5 s
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gk1 | 100x40 | 1952.02 | 2139.22 | 11.30 | ref | ref | ref | ref | ref | ref | ref |
| gb1 | 100x40 | 1952.02 | 2139.22 | 11.30 | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) | 0.00e+00 (0.0e+00) |

## reference: gb-fine

### t = 0.02 s
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gb-fine | 100x40 | 1845.79 | 106.64 | 10.90 | ref | ref | ref | ref | ref | ref | ref |
| gb1 | 100x40 | 1844.49 | 102.26 | 10.90 | 7.65e-04 (2.8e-03) | 1.14e-04 (1.1e-03) | 1.88e-04 (1.1e-03) | 1.50e-03 (1.4e-02) | 3.42e-03 (3.2e-02) | 5.01e-04 (1.7e-03) | 6.51e-04 (1.6e-03) |

### t = 0.05 s
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gb-fine | 100x40 | 1762.85 | 1192.41 | 11.90 | ref | ref | ref | ref | ref | ref | ref |
| gb1 | 100x40 | 1761.81 | 1200.66 | 11.90 | 4.00e-04 (1.4e-03) | 7.44e-05 (4.6e-04) | 2.42e-04 (7.6e-04) | 5.28e-04 (1.7e-03) | 9.18e-04 (3.8e-03) | 5.66e-04 (2.9e-03) | 4.08e-04 (2.1e-03) |

### t = 0.1 s
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gb-fine | 100x40 | 1915.12 | 1989.64 | 11.50 | ref | ref | ref | ref | ref | ref | ref |
| gb1 | 100x40 | 1915.29 | 1988.31 | 11.50 | 2.04e-04 (8.0e-04) | 1.28e-05 (1.1e-04) | 1.93e-04 (9.9e-04) | 2.46e-04 (1.0e-03) | 2.79e-04 (1.4e-03) | 2.18e-04 (1.2e-03) | 6.79e-05 (2.8e-04) |

### t = 0.2 s
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gb-fine | 100x40 | 1951.74 | 2135.81 | 11.30 | ref | ref | ref | ref | ref | ref | ref |
| gb1 | 100x40 | 1951.79 | 2135.80 | 11.30 | 2.25e-05 (7.8e-05) | 9.20e-06 (2.4e-05) | 1.81e-05 (8.1e-05) | 2.27e-05 (1.3e-04) | 2.88e-05 (1.2e-04) | 1.94e-05 (9.8e-05) | 2.72e-06 (1.8e-05) |

### t = 0.5 s
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gb-fine | 100x40 | 1952.02 | 2139.22 | 11.30 | ref | ref | ref | ref | ref | ref | ref |
| gb1 | 100x40 | 1952.02 | 2139.22 | 11.30 | 1.37e-06 (6.9e-06) | 1.61e-07 (7.2e-07) | 7.95e-07 (4.5e-06) | 1.66e-06 (1.0e-05) | 6.64e-07 (3.8e-06) | 9.18e-07 (4.0e-06) | 1.78e-07 (7.5e-07) |

# Tolerances read back from each run (count value) and entries changed
T1-any-co02: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 constant/chemistryProperties:chemistryType/solver=ode constant/chemistryProperties:odeCoeffs/solver=Rosenbrock34 constant/chemistryProperties:odeCoeffs/relTol=1e-4 constant/chemistryProperties:odeCoeffs/absTol=1e-11 system/controlDict:maxCo=0.2
T1-bal-co0025: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/controlDict:maxCo=0.025
T1-bal-co005: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/controlDict:maxCo=0.05
T1-bal-co01: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/controlDict:maxCo=0.1
T1-bal-co02: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/controlDict:maxCo=0.2
T1-balstrict-co01: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/controlDict:maxCo=0.1 system/controlDict:balanced={ quickAbs 0; quickRel 0; }
T1-ns-co002: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 constant/combustionProperties:laminarCoeffs/integrateReactionRate=no system/controlDict:maxCo=0.02
T1-ns-co005: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 constant/combustionProperties:laminarCoeffs/integrateReactionRate=no system/controlDict:maxCo=0.05
T1-stock-co0025: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/controlDict:maxCo=0.025
T1-stock-co005: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/controlDict:maxCo=0.05
T1-stock-co01: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/controlDict:maxCo=0.1
T2-bal-co0025: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/controlDict:maxCo=0.025
T2-bal-co005: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/controlDict:maxCo=0.05
T2-bal-co01: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/controlDict:maxCo=0.1
T2-stock-co005: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/controlDict:maxCo=0.05
C1-bal-co001: 2 1e-09 3 1e-12 | continues runs/T1-bal-co0025 from 0.5 system/controlDict:startFrom=latestTime system/controlDict:endTime=0.65 system/controlDict:deltaT=1e-6 system/controlDict:maxCo=0.01
C1-ns-co0002: 2 1e-09 3 1e-12 | continues runs/T1-bal-co0025 from 0.5 system/controlDict:startFrom=latestTime system/controlDict:endTime=0.65 system/controlDict:deltaT=1e-6 constant/combustionProperties:laminarCoeffs/integrateReactionRate=no system/controlDict:maxCo=0.002
C1-ns-co0005: 2 1e-09 3 1e-12 | continues runs/T1-bal-co0025 from 0.5 system/controlDict:startFrom=latestTime system/controlDict:endTime=0.65 system/controlDict:deltaT=1e-6 constant/combustionProperties:laminarCoeffs/integrateReactionRate=no system/controlDict:maxCo=0.005
C1-ns-co001: 2 1e-09 3 1e-12 | continues runs/T1-bal-co0025 from 0.5 system/controlDict:startFrom=latestTime system/controlDict:endTime=0.65 system/controlDict:deltaT=1e-6 constant/combustionProperties:laminarCoeffs/integrateReactionRate=no system/controlDict:maxCo=0.01
C1-stock-co0002: 2 1e-09 3 1e-12 | continues runs/T1-bal-co0025 from 0.5 system/controlDict:startFrom=latestTime system/controlDict:endTime=0.65 system/controlDict:deltaT=1e-6 system/controlDict:maxCo=0.002
C1-stock-co0005: 2 1e-09 3 1e-12 | continues runs/T1-stock-co0025 from 0.5 system/controlDict:startFrom=latestTime system/controlDict:endTime=0.65 system/controlDict:deltaT=1e-6 system/controlDict:maxCo=0.005
C1-stock-co001: 2 1e-09 3 1e-12 | continues runs/T1-stock-co0025 from 0.5 system/controlDict:startFrom=latestTime system/controlDict:endTime=0.65 system/controlDict:deltaT=1e-6 system/controlDict:maxCo=0.01
P1-mp-co00125: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/controlDict:endTime=0.1 system/fvSolution:PIMPLE/momentumPredictor=yes system/controlDict:maxCo=0.0125
P1-mp-co0025: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/controlDict:endTime=0.1 system/fvSolution:PIMPLE/momentumPredictor=yes system/controlDict:maxCo=0.025
P1-mp-co005: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/controlDict:endTime=0.1 system/fvSolution:PIMPLE/momentumPredictor=yes system/controlDict:maxCo=0.05
P2-mp-co00125: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/controlDict:endTime=0.1 system/fvSolution:PIMPLE/momentumPredictor=yes system/controlDict:maxCo=0.0125
P2-mp-co0025: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/controlDict:endTime=0.1 system/fvSolution:PIMPLE/momentumPredictor=yes system/controlDict:maxCo=0.025
P2-mp-co005: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/controlDict:endTime=0.1 system/fvSolution:PIMPLE/momentumPredictor=yes system/controlDict:maxCo=0.05
E1-co01: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/fvSolution:PIMPLE/momentumPredictor=yes system/controlDict:writeInterval=0.001 system/controlDict:endTime=0.012 system/controlDict:maxCo=0.1
E2-co01: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/fvSolution:PIMPLE/momentumPredictor=yes system/controlDict:writeInterval=0.001 system/controlDict:endTime=0.012 system/controlDict:maxCo=0.1
E3-co01: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/fvSolution:PIMPLE/momentumPredictor=yes system/controlDict:writeInterval=0.001 system/controlDict:endTime=0.012 system/fvSolution:solvers/p/solver=GAMG system/fvSolution:solvers/p/smoother=DICGaussSeidel system/controlDict:maxCo=0.1
A160: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/fvSolution:PIMPLE/momentumPredictor=yes system/controlDict:writeInterval=0.001 system/controlDict:endTime=0.012 system/controlDict:maxCo=0.1
A320: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/fvSolution:PIMPLE/momentumPredictor=yes system/controlDict:writeInterval=0.001 system/controlDict:endTime=0.012 system/controlDict:maxCo=0.1
X400: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/fvSolution:PIMPLE/momentumPredictor=yes system/controlDict:writeInterval=0.001 system/controlDict:endTime=0.012 system/controlDict:maxCo=0.1
X800: 2 1e-09 3 1e-12 | system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 system/fvSolution:PIMPLE/momentumPredictor=yes system/controlDict:writeInterval=0.001 system/controlDict:endTime=0.012 system/controlDict:maxCo=0.1

# 100x40, reference T1-bal-co0025, t 0.02
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| T1-bal-co0025 | 100x40 | 1860.79 | 149.95 | 10.90 | ref | ref | ref | ref | ref | ref | ref |
| T1-bal-co005 | 100x40 | 1859.36 | 142.83 | 10.90 | 6.83e-03 (2.4e-02) | 2.79e-03 (1.5e-02) | 1.51e-03 (6.0e-03) | 7.79e-03 (3.4e-02) | 7.79e-03 (3.4e-02) | 8.86e-03 (2.1e-02) | 1.67e-02 (3.9e-02) |
| T1-bal-co01 | 100x40 | 1856.54 | 130.74 | 10.90 | 1.95e-02 (7.0e-02) | 7.90e-03 (4.2e-02) | 4.23e-03 (1.4e-02) | 2.05e-02 (9.2e-02) | 2.05e-02 (9.2e-02) | 2.53e-02 (5.8e-02) | 4.74e-02 (1.1e-01) |
| T1-bal-co02 | 100x40 | 1852.72 | 117.64 | 10.90 | 3.71e-02 (1.4e-01) | 1.44e-02 (7.4e-02) | 8.42e-03 (2.4e-02) | 3.29e-02 (1.5e-01) | 3.29e-02 (1.5e-01) | 4.81e-02 (1.1e-01) | 8.85e-02 (1.9e-01) |
| T1-stock-co0025 | 100x40 | 1859.92 | 153.08 | 10.90 | 2.71e-03 (8.5e-03) | 1.42e-04 (1.0e-03) | 3.06e-03 (1.1e-02) | 4.92e-03 (3.1e-02) | 4.92e-03 (3.1e-02) | 1.33e-03 (8.9e-03) | 6.97e-04 (3.4e-03) |
| T1-stock-co005 | 100x40 | 1858.17 | 144.36 | 10.90 | 7.65e-03 (2.6e-02) | 2.69e-03 (1.4e-02) | 2.08e-03 (9.8e-03) | 8.31e-03 (4.6e-02) | 8.31e-03 (4.6e-02) | 8.68e-03 (2.0e-02) | 1.67e-02 (3.9e-02) |
| T1-stock-co01 | 100x40 | 1854.79 | 130.04 | 10.90 | 1.98e-02 (7.2e-02) | 7.86e-03 (4.2e-02) | 2.96e-03 (1.8e-02) | 2.37e-02 (1.2e-01) | 2.37e-02 (1.2e-01) | 2.51e-02 (5.7e-02) | 4.78e-02 (1.1e-01) |
| T1-ns-co002 | 100x40 | 1860.36 | 152.82 | 10.90 | 1.94e-03 (6.4e-03) | 7.11e-04 (3.8e-03) | 2.16e-03 (6.9e-03) | 3.20e-03 (1.7e-02) | 3.20e-03 (1.7e-02) | 2.74e-03 (7.3e-03) | 3.13e-03 (7.8e-03) |
| T1-ns-co005 | 100x40 | 1858.32 | 139.59 | 10.90 | 8.46e-03 (3.0e-02) | 2.29e-03 (1.2e-02) | 3.33e-03 (2.0e-02) | 1.09e-02 (4.9e-02) | 1.09e-02 (4.9e-02) | 1.38e-02 (3.8e-02) | 2.43e-02 (5.2e-02) |
| r1 | 100x40 | 1868.77 | 158.04 | 10.90 | 1.54e-02 (5.2e-02) | 1.05e-02 (1.0e-01) | 3.21e-03 (2.6e-02) | 1.68e-02 (8.1e-02) | 1.68e-02 (8.1e-02) | 1.75e-02 (4.1e-02) | 2.77e-02 (9.5e-02) |

# 100x40, reference T1-bal-co0025, t 0.05
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| T1-bal-co0025 | 100x40 | 1837.35 | 1293.20 | 11.90 | ref | ref | ref | ref | ref | ref | ref |
| T1-bal-co005 | 100x40 | 1830.66 | 1266.58 | 11.90 | 2.76e-03 (7.1e-03) | 2.99e-03 (8.4e-03) | 1.76e-03 (5.3e-03) | 7.88e-03 (2.3e-02) | 7.88e-03 (2.3e-02) | 6.41e-03 (2.0e-02) | 4.73e-03 (1.8e-02) |
| T1-bal-co01 | 100x40 | 1817.03 | 1207.62 | 11.90 | 8.65e-03 (2.3e-02) | 9.64e-03 (2.6e-02) | 5.94e-03 (1.8e-02) | 2.37e-02 (7.2e-02) | 2.37e-02 (7.2e-02) | 2.10e-02 (6.3e-02) | 1.62e-02 (5.9e-02) |
| T1-bal-co02 | 100x40 | 1796.00 | 1109.13 | 11.90 | 1.90e-02 (5.3e-02) | 2.19e-02 (5.6e-02) | 1.44e-02 (4.5e-02) | 4.77e-02 (1.6e-01) | 4.77e-02 (1.6e-01) | 4.64e-02 (1.3e-01) | 3.78e-02 (1.3e-01) |
| T1-stock-co0025 | 100x40 | 1836.03 | 1303.69 | 11.90 | 2.45e-03 (7.8e-03) | 3.42e-04 (8.5e-04) | 3.19e-03 (1.2e-02) | 5.63e-03 (1.5e-02) | 5.63e-03 (1.5e-02) | 1.36e-03 (6.7e-03) | 6.84e-04 (1.9e-03) |
| T1-stock-co005 | 100x40 | 1823.95 | 1272.69 | 11.90 | 4.32e-03 (1.5e-02) | 3.20e-03 (9.0e-03) | 3.46e-03 (1.5e-02) | 8.30e-03 (4.1e-02) | 8.30e-03 (4.1e-02) | 6.51e-03 (2.1e-02) | 4.53e-03 (1.7e-02) |
| T1-stock-co01 | 100x40 | 1796.87 | 1206.29 | 11.90 | 1.03e-02 (3.4e-02) | 9.74e-03 (2.6e-02) | 6.24e-03 (2.0e-02) | 2.61e-02 (9.6e-02) | 2.61e-02 (9.6e-02) | 2.17e-02 (6.6e-02) | 1.63e-02 (5.9e-02) |
| T1-ns-co002 | 100x40 | 1845.27 | 1163.02 | 11.90 | 3.30e-03 (2.0e-02) | 3.54e-04 (1.0e-03) | 2.46e-03 (1.8e-02) | 9.77e-03 (6.1e-02) | 9.77e-03 (6.1e-02) | 1.36e-02 (7.3e-02) | 1.74e-03 (1.2e-02) |
| T1-ns-co005 | 100x40 | 1860.48 | 619.93 | 12.10 | 2.24e-02 (9.9e-02) | 3.99e-03 (1.1e-02) | 1.99e-02 (1.0e-01) | 4.96e-02 (2.6e-01) | 4.96e-02 (2.6e-01) | 6.57e-02 (2.8e-01) | 1.59e-02 (8.6e-02) |
| r1 | 100x40 | 1846.70 | 1306.56 | 11.90 | 5.75e-03 (2.3e-02) | 4.51e-03 (1.2e-02) | 2.06e-03 (1.2e-02) | 1.12e-02 (5.5e-02) | 1.12e-02 (5.5e-02) | 6.21e-03 (1.9e-02) | 4.06e-03 (1.7e-02) |

# 100x40, reference T1-bal-co0025, t 0.1
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| T1-bal-co0025 | 100x40 | 2054.06 | 2210.18 | 11.70 | ref | ref | ref | ref | ref | ref | ref |
| T1-bal-co005 | 100x40 | 2051.51 | 2202.68 | 11.70 | 1.06e-03 (3.4e-03) | 3.97e-04 (1.5e-03) | 8.43e-04 (6.4e-03) | 2.81e-03 (7.2e-03) | 2.81e-03 (7.2e-03) | 1.83e-03 (1.1e-02) | 6.01e-04 (2.3e-03) |
| T1-bal-co01 | 100x40 | 2045.78 | 2185.47 | 11.70 | 4.12e-03 (1.2e-02) | 1.38e-03 (5.0e-03) | 3.80e-03 (2.4e-02) | 9.70e-03 (2.5e-02) | 9.70e-03 (2.5e-02) | 6.39e-03 (1.8e-02) | 2.37e-03 (8.9e-03) |
| T1-bal-co02 | 100x40 | 2033.58 | 2149.00 | 11.70 | 1.34e-02 (4.0e-02) | 4.18e-03 (1.5e-02) | 1.42e-02 (7.0e-02) | 2.49e-02 (6.2e-02) | 2.49e-02 (6.2e-02) | 1.76e-02 (5.5e-02) | 7.39e-03 (2.6e-02) |
| T1-stock-co0025 | 100x40 | 2049.68 | 2216.71 | 11.70 | 2.43e-03 (9.0e-03) | 4.71e-04 (1.2e-03) | 2.93e-03 (1.4e-02) | 3.24e-03 (1.5e-02) | 3.24e-03 (1.5e-02) | 1.97e-03 (9.4e-03) | 4.31e-04 (1.8e-03) |
| T1-stock-co005 | 100x40 | 2036.86 | 2212.14 | 11.70 | 2.72e-03 (1.4e-02) | 6.41e-04 (2.2e-03) | 3.04e-03 (1.6e-02) | 4.31e-03 (2.2e-02) | 4.31e-03 (2.2e-02) | 2.50e-03 (1.4e-02) | 5.82e-04 (2.3e-03) |
| T1-stock-co01 | 100x40 | 2013.78 | 2185.62 | 11.70 | 5.38e-03 (2.3e-02) | 1.46e-03 (5.3e-03) | 4.01e-03 (2.1e-02) | 1.09e-02 (3.7e-02) | 1.09e-02 (3.7e-02) | 7.27e-03 (2.2e-02) | 2.33e-03 (8.9e-03) |
| T1-ns-co002 | 100x40 | 2087.93 | 3397.18 | 11.90 | 2.64e-02 (9.3e-02) | 6.17e-03 (1.6e-02) | 2.42e-02 (1.1e-01) | 3.39e-02 (1.5e-01) | 3.39e-02 (1.5e-01) | 4.97e-02 (2.0e-01) | 1.31e-02 (8.5e-02) |
| T1-ns-co005 | 100x40 | 2128.90 | 4423.39 | 12.10 | 8.11e-02 (2.6e-01) | 1.88e-02 (5.1e-02) | 7.73e-02 (3.1e-01) | 1.01e-01 (3.9e-01) | 1.01e-01 (3.9e-01) | 9.55e-02 (3.2e-01) | 2.94e-02 (1.4e-01) |
| r1 | 100x40 | 2054.78 | 2199.53 | 11.70 | 2.33e-03 (9.9e-03) | 2.13e-03 (5.0e-03) | 1.58e-03 (1.3e-02) | 2.16e-03 (1.8e-02) | 2.16e-03 (1.8e-02) | 1.75e-03 (7.8e-03) | 2.02e-03 (1.3e-02) |

# 100x40, reference T1-bal-co0025, t 0.2
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| T1-bal-co0025 | 100x40 | 2112.87 | 2376.73 | 11.50 | ref | ref | ref | ref | ref | ref | ref |
| T1-bal-co005 | 100x40 | 2112.77 | 2376.04 | 11.50 | 3.00e-04 (1.5e-03) | 1.76e-04 (5.5e-04) | 3.02e-04 (2.5e-03) | 4.16e-04 (2.5e-03) | 4.16e-04 (2.5e-03) | 5.95e-04 (8.8e-03) | 1.50e-04 (1.5e-03) |
| T1-bal-co01 | 100x40 | 2112.46 | 2371.23 | 11.50 | 7.40e-04 (2.6e-03) | 5.10e-04 (1.5e-03) | 6.50e-04 (4.7e-03) | 1.09e-03 (4.6e-03) | 1.09e-03 (4.6e-03) | 8.12e-04 (5.7e-03) | 3.11e-04 (1.4e-03) |
| T1-bal-co02 | 100x40 | 2112.44 | 2370.24 | 11.50 | 2.52e-03 (8.1e-03) | 1.47e-03 (4.3e-03) | 2.18e-03 (1.4e-02) | 3.18e-03 (1.3e-02) | 3.18e-03 (1.3e-02) | 1.77e-03 (6.6e-03) | 5.32e-04 (2.7e-03) |
| T1-stock-co0025 | 100x40 | 2108.69 | 2385.89 | 11.50 | 2.97e-03 (1.1e-02) | 7.01e-04 (1.7e-03) | 3.48e-03 (1.8e-02) | 3.61e-03 (1.8e-02) | 3.61e-03 (1.8e-02) | 2.39e-03 (1.0e-02) | 5.22e-04 (2.1e-03) |
| T1-stock-co005 | 100x40 | 2096.91 | 2382.77 | 11.50 | 2.92e-03 (1.6e-02) | 4.24e-04 (1.1e-03) | 3.70e-03 (2.3e-02) | 3.82e-03 (2.4e-02) | 3.82e-03 (2.4e-02) | 2.11e-03 (8.8e-03) | 3.67e-04 (1.5e-03) |
| T1-stock-co01 | 100x40 | 2077.98 | 2377.14 | 11.50 | 3.66e-03 (2.3e-02) | 2.97e-04 (1.4e-03) | 4.56e-03 (3.1e-02) | 4.89e-03 (3.3e-02) | 4.89e-03 (3.3e-02) | 2.21e-03 (1.1e-02) | 2.51e-04 (1.7e-03) |
| T1-ns-co002 | 100x40 | 2147.71 | 4221.84 | 11.70 | 3.65e-02 (1.2e-01) | 8.42e-03 (2.3e-02) | 3.54e-02 (1.5e-01) | 4.05e-02 (1.6e-01) | 4.05e-02 (1.6e-01) | 7.47e-02 (2.8e-01) | 2.77e-02 (1.8e-01) |
| T1-ns-co005 | 100x40 | 2181.53 | 3648.46 | 12.10 | 1.09e-01 (3.4e-01) | 1.81e-02 (5.1e-02) | 1.10e-01 (4.2e-01) | 1.20e-01 (4.5e-01) | 1.20e-01 (4.5e-01) | 5.22e-02 (2.3e-01) | 3.26e-02 (9.5e-02) |
| r1 | 100x40 | 2111.05 | 2366.62 | 11.50 | 2.34e-03 (8.1e-03) | 6.88e-04 (1.6e-03) | 2.90e-03 (1.4e-02) | 2.99e-03 (1.4e-02) | 2.99e-03 (1.4e-02) | 2.12e-03 (1.0e-02) | 2.01e-03 (1.3e-02) |

# 100x40, reference T1-bal-co0025, t 0.5
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| T1-bal-co0025 | 100x40 | 2114.04 | 2379.93 | 11.50 | ref | ref | ref | ref | ref | ref | ref |
| T1-bal-co005 | 100x40 | 2113.89 | 2378.87 | 11.50 | 2.75e-04 (1.5e-03) | 6.78e-05 (2.6e-04) | 3.71e-04 (2.9e-03) | 3.81e-04 (2.9e-03) | 3.81e-04 (2.9e-03) | 6.60e-04 (8.3e-03) | 1.62e-04 (1.7e-03) |
| T1-bal-co01 | 100x40 | 2113.60 | 2379.31 | 11.50 | 6.04e-04 (2.9e-03) | 9.05e-05 (4.5e-04) | 7.80e-04 (5.6e-03) | 7.94e-04 (5.7e-03) | 7.94e-04 (5.7e-03) | 1.04e-03 (1.1e-02) | 2.20e-04 (2.2e-03) |
| T1-bal-co02 | 100x40 | 2113.70 | 2378.69 | 11.50 | 7.47e-04 (3.3e-03) | 1.24e-04 (6.1e-04) | 9.86e-04 (6.3e-03) | 1.00e-03 (6.3e-03) | 1.00e-03 (6.3e-03) | 1.05e-03 (1.1e-02) | 3.59e-04 (2.3e-03) |
| T1-stock-co0025 | 100x40 | 2110.62 | 2388.63 | 11.50 | 2.99e-03 (1.1e-02) | 6.90e-04 (1.8e-03) | 3.39e-03 (1.6e-02) | 3.51e-03 (1.7e-02) | 3.51e-03 (1.7e-02) | 2.88e-03 (2.9e-02) | 7.57e-04 (8.1e-03) |
| T1-stock-co005 | 100x40 | 2097.90 | 2385.65 | 11.30 | 2.93e-03 (1.5e-02) | 4.88e-04 (1.2e-03) | 3.64e-03 (2.2e-02) | 3.76e-03 (2.3e-02) | 3.76e-03 (2.3e-02) | 2.17e-03 (1.0e-02) | 3.66e-04 (1.5e-03) |
| T1-stock-co01 | 100x40 | 2079.12 | 2379.97 | 11.30 | 3.90e-03 (2.4e-02) | 2.26e-04 (1.4e-03) | 5.09e-03 (3.2e-02) | 5.30e-03 (3.4e-02) | 5.30e-03 (3.4e-02) | 2.21e-03 (1.1e-02) | 2.53e-04 (2.1e-03) |
| T1-ns-co002 | 100x40 | 2150.81 | 4107.86 | 11.70 | 3.84e-02 (1.2e-01) | 8.38e-03 (2.3e-02) | 3.73e-02 (1.6e-01) | 4.22e-02 (1.7e-01) | 4.22e-02 (1.7e-01) | 6.98e-02 (2.6e-01) | 2.07e-02 (1.5e-01) |
| T1-ns-co005 | 100x40 | 2184.72 | 4222.42 | 12.10 | 1.14e-01 (3.5e-01) | 1.51e-02 (4.2e-02) | 1.14e-01 (4.4e-01) | 1.24e-01 (4.7e-01) | 1.24e-01 (4.7e-01) | 7.99e-02 (3.1e-01) | 2.91e-02 (1.3e-01) |
| r1 | 100x40 | 2112.29 | 2369.57 | 11.50 | 2.51e-03 (9.3e-03) | 5.62e-04 (1.3e-03) | 3.11e-03 (1.6e-02) | 3.20e-03 (1.6e-02) | 3.20e-03 (1.6e-02) | 2.31e-03 (1.2e-02) | 2.02e-03 (1.3e-02) |

# 200x80, reference T2-bal-co005 (r1, L2: our solver), t 0.2
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| T2-bal-co005 | 200x80 | 2110.64 | 2370.18 | 11.45 | ref | ref | ref | ref | ref | ref | ref |
| T2-bal-co01 | 200x80 | 2110.00 | 2369.38 | 11.45 | 1.51e-03 (3.9e-03) | 8.34e-04 (2.6e-03) | 1.33e-03 (6.4e-03) | 1.90e-03 (6.1e-03) | 1.90e-03 (6.1e-03) | 9.97e-04 (5.4e-03) | 3.32e-04 (1.3e-03) |
| T1-bal-co0025 | 100x40 | 2112.87 | 2376.73 | 11.50 | 1.47e-03 (4.1e-03) | 8.94e-04 (2.7e-03) | 1.30e-03 (7.7e-03) | 1.79e-03 (7.9e-03) | 1.79e-03 (7.9e-03) | 1.33e-03 (7.8e-03) | 1.68e-03 (1.1e-02) |
| L2 | 200x80 | 2110.28 | 2366.88 | 11.45 | 7.77e-04 (2.8e-03) | 8.30e-05 (4.7e-04) | 1.11e-03 (5.4e-03) | 1.14e-03 (5.2e-03) | 1.14e-03 (5.2e-03) | 7.02e-04 (6.6e-03) | 6.46e-04 (5.7e-03) |

# 200x80, reference T2-bal-co005 (r1, L2: our solver), t 0.5
| run | mesh | peak T [K] | heat release [W/m] | flame x [mm] | T rms (max) | CH4 rms (max) | O2 rms (max) | CO2 rms (max) | H2O rms (max) | Ux rms (max) | Uy rms (max) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| T2-bal-co005 | 200x80 | 2112.81 | 2373.18 | 11.45 | ref | ref | ref | ref | ref | ref | ref |
| T2-bal-co01 | 200x80 | 2112.78 | 2372.97 | 11.45 | 8.46e-05 (5.3e-04) | 1.44e-05 (9.1e-05) | 1.10e-04 (1.0e-03) | 1.12e-04 (1.0e-03) | 1.12e-04 (1.0e-03) | 2.35e-04 (5.0e-03) | 6.07e-05 (8.6e-04) |
| T1-bal-co0025 | 100x40 | 2114.04 | 2379.93 | 11.50 | 1.63e-03 (6.2e-03) | 4.19e-04 (1.4e-03) | 1.96e-03 (1.1e-02) | 2.03e-03 (1.1e-02) | 2.03e-03 (1.1e-02) | 1.49e-03 (9.7e-03) | 1.69e-03 (1.0e-02) |
| L2 | 200x80 | 2112.19 | 2369.97 | 11.45 | 7.44e-04 (2.8e-03) | 1.64e-04 (3.9e-04) | 9.56e-04 (5.3e-03) | 9.82e-04 (5.3e-03) | 9.82e-04 (5.3e-03) | 7.47e-04 (5.1e-03) | 6.33e-04 (5.7e-03) |

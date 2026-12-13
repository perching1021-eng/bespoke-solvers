# Run: item2-oftuned-accuracy (external review ITEM 2 (c)/(d): accuracy of the tuned-OpenFOAM candidates and the selection)

**Question.** Do the fastest 3 numerics configs among C4–C9 (lab-2 screen, record item2-oftuned-screen-m2) keep pimpleFoam's accuracy
against the MKM DNS? Which config is "tuned OpenFOAM" (ADR-0004 rule 2)?
- Pre-registered rule (`prereg-item2.md` in item2-oftuned-screen-m2): the same §1 gate ours must pass,
  $\varepsilon_q + 2\sigma_q \le \varepsilon_q(\text{stock}) + 0.01$ on all 5 quantities, plus score.py's Re_τ rule. If none passes,
  tuned = hygiene + D*.
- Amendment sent to orch at 20:57 UTC, before any accuracy result, primary unchanged:
  - **S1** (the A-009 precedent): $\varepsilon_q \le \varepsilon_q(\text{stock}) + 2\sigma_q$;
  - **S2** (point estimate): $\varepsilon_q \le \varepsilon_q(\text{stock}) + 0.01$;
  - each with the same Re_τ rule;
  - a card for each only if it picks a different config.
- The observation that triggered the amendment: stock judged against itself fails the primary rule, because its own 2σ exceeds the
  0.01 slack on 4 quantities.

**Setup.** lab-4 lab job 457, 21:00–21:27 UTC (`jobs/`), untimed, the three runs concurrent.
- `run_accuracy.sh` (main 52785b5), stock mesh, consistent IC, T_HALF 1500, np 4: the same as the stock baseline o007-of-consistent.
- Configs:
  - **C4**: pFinal relTol 0.05;
  - **C9**: C4 + GAMG smoother DIC for p and pFinal;
  - **C8**: PIMPLE nCorrectors 1.
- The edits are echoed in `out/extra-*/foamSet.txt`.
- Post-processing: forcing_retau.py and `to_profile.py --start 1500 --times 3000 4500`.
- `results/oftuned/judge.py` (copied here) recomputes errors.json with main's compare.py for the candidates and for stock, from
  o007's own profiles. That reproduces o007's record exactly: U+ 0.1050±0.0016 … Re_τ 345.06.

**Result** (`judge/judge.txt`):
```
stock: U+ 0.1050±0.0016, urms+ 0.1788±0.0094, vrms+ 0.1861±0.0175, wrms+ 0.1347±0.0161, uv+ 0.0723±0.0111, Re_tau 345.06 (window 20.7 eddy turnovers)
Re_tau rule: |Re_tau - 395| <= 53.89, i.e. Re_tau >= 341.11

C4: U+ 0.1040±0.0008, urms+ 0.1896±0.0061, vrms+ 0.1842±0.0087, wrms+ 0.1487±0.0107, uv+ 0.0732±0.0189, Re_tau 345.55, window 20.7
    primary FAIL  (urms+ 0.2018 > 0.1888; vrms+ 0.2017 > 0.1961; wrms+ 0.1701 > 0.1447; uv+ 0.1110 > 0.0823)
    S1      PASS
    S2      FAIL  (urms+ 0.1896 > 0.1888; wrms+ 0.1487 > 0.1447)
C9: U+ 0.1056±0.0015, urms+ 0.2020±0.0230, vrms+ 0.1905±0.0057, wrms+ 0.1513±0.0166, uv+ 0.0757±0.0067, Re_tau 345.12, window 20.7
    primary FAIL  (urms+ 0.2479 > 0.1888; vrms+ 0.2020 > 0.1961; wrms+ 0.1845 > 0.1447; uv+ 0.0891 > 0.0823)
    S1      PASS
    S2      FAIL  (urms+ 0.2020 > 0.1888; wrms+ 0.1513 > 0.1447)
C8: U+ 0.1021±0.0012, urms+ 0.1774±0.0035, vrms+ 0.1850±0.0063, wrms+ 0.1299±0.0088, uv+ 0.0724±0.0051, Re_tau 345.86, window 20.8
    primary FAIL  (vrms+ 0.1976 > 0.1961; wrms+ 0.1476 > 0.1447; uv+ 0.0826 > 0.0823)
    S1      PASS
    S2      PASS
```
- All four runs average over the same 20.7–20.8 eddy turnovers. Re_τ is 345.1–345.9 against stock's 345.06, so none trips the Re_τ rule
  (>= 341.11).
- The configs lie close to stock. C8 is at or below stock's point errors on U+, u'+, v'+, w'+ and uv+, within 0.003. C4 and C9 are
  0.006–0.023 above stock on u'+ and w'+.

**Selection by the pre-registered rule: no config passes the primary rule, so tuned OpenFOAM = hygiene + D\*** (decomposition only: (2 1 2) at
np 4, (1 1 2) at np 2).
- C8 misses the primary rule narrowly: v'+ 0.1976 against 0.1961, w'+ 0.1476 against 0.1447, uv+ 0.0826 against 0.0823.
- Sensitivities (amendment): **S1 picks C4** (all three pass; C4 is the fastest, 0.728 s at x16 np 4 on lab-2). **S2 picks C8** (only C8
  passes; 0.761 s).
- Per the amendment, three tuned series follow on d1 and lab-4: D* (primary), C4 (S1), C8 (S2). Jobs 459–464.

`out/`: the three profile sets, extra-*/ (forcing_retau, to_profile, compare output, the log head and tail, max Courant, foamSet),
run-*.log. `judge/`: judge.txt, judge.json, and the recomputed errors.json per profile set. `457-*.log`: the job log.

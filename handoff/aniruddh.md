_Updated: 2026-12-13 06:35 UTC (aniruddh's agent)_

## Now
- **O-019** (claimed; Aniruddh's question: why ~6.8x pimpleFoam's cells). Step 1 done: `o019-facts-from-records` (facts table, u_tau
  finding, u'+ band analysis, H1 snapshot estimate, H2 = no setup difference). Lab-2 **job 348** running (pre-registered in the O-019 note):
  face-variance Stats build (branch `aniruddh/O-019-face-variance` 03e8e12, no PR yet), R1 = v4 acc rerun (profile.csv must be identical to
  v4's), R2/R3 z2 and stock reruns, R4/R5 box test (4x2x2 vs 6.4x2x3.2 at 40x50x60 spacing), R6/R7 Cw 0.5/0.2 at 40x50x30. Output
  `results/o019run` on lab-2; analysis scripts `results/o019/{facts,h1_filter,h1_eps}.py` (compare.py's functions).
  Next: copy back, ε with `profile_face*.csv` via compare.py (`--sim profile_face.csv --halves ... profile_face_h1/h2.csv`), the box
  test's y+>=100 u'+ band (facts.py), the Cw trend; register; then step 4 proposal (candidate mesh, e.g. 40x50x48 -> 60x76x72, as its own
  pre-registered card; and whether the face statistic should become the gate statistic: needs orch, it changes the measurement).
- **A-033 (v6)**: step 0 PASSED (`a033-v6-step0-lab-12900k`: picks = v5, acc/ref2/h590 identity + keys-off IDENTICAL). Waiting for orch's
  timing OK. Timing jobs ready, NOT queued: `results/a025/jobs/185-X-a033-perf-m4.sh` (lab-4) and `336-X-a033-perf-d1.sh` (d1); copy with
  ssh cat (lab-4: scp hangs), verify md5, cp into `results/queue/pending/`. Then the card with `bench/score.py` like v5.
- **A-034** in review: PR #109 (rounding-level; A-035 adopted it: `a035-wale-simd-acc-60x76x90-lab-12900k-2`). Not in v6.
- **O-018** ledger due Tue 15 Dec 10:30 UTC; add the A-032 row (merged #107, x16 np4 0.963, `a032-projection-fused-lab-12900k-4`) and the
  v6 row if CLAIMABLE. **T-020** report due Wed 16 Dec: O-019 steps 1-2 as "in progress".

## Facts to remember
- Hosts only in `results/remote.txt`; redact (`results/redact_host.py`) before `run add`. Lab job logs: `results/queue/logs/`.
- Watcher: `bash /tmp/claude-1001/s/905782694083/scratchpad/watch5.sh` (exits on any job end).
- Orch's rules for O-019: no fitting to 395 (590 hold-out), no gate/spec changes, lab-2 only while v6 times on d1 + lab-4.

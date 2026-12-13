# Scorecard v7, r0 (A-036): as first built — **NOT CLAIMABLE** (one point fails the spread rule)

Registered before the approved re-time, at orch's request (11:22 UTC). The final card is `scorecard-v7-a036`; it cites this one.

**Card:** `card.txt`, built by `build_manifest.py` from `manifest.json`. The spec is `sha256:00b403d0ac76`: box_cells 40x50x48,
PR #120; nothing else changed, and §1–3 do not read box_cells.
- **Gates:** the confirmation runs (`a036-c1-confirmation-noise029`), face statistic, own $u_\tau$; accuracy, hold-out and refinement
  all PASS.
- **dt.ours:** 0.283915126.
- **Timing:** `a036-v7perf-lab-12900k` (d1 job 339) and `a036-v7perf-lab-12900k-4` (lab-4 job 188). pimpleFoam is v6's series; its
  controls are −0.25 % on d1 and +0.19 % on lab-4, so both series stand.

**Verdict: perf+replication FAIL**, on one point out of 18:
- d1 stock np 4 has ours' spread at 5.7 % (limit 5 %). The repeats are 5.024 / 5.048 / 5.282 / 5.323 / 5.213 ms, on two levels.
- Replication itself passes: 2 machines, 3 % disagreement.
- The headline reads 15.39x on d1 and 15.93x on lab-4 (x16 np 4). **Do not quote: this card is NOT CLAIMABLE.**

**Disclosure.** The stock runs lasted about 9 s, under the harness's ≥ 10 s guideline. Ours ran faster than predicted, and
`OURS_STEPS` was set from v6's cell-steps, i.e. effectively from the prediction.

**What follows (orch's DECISION, 11:22 UTC, rule stated before any re-run):**
- **One** re-time of d1's whole stock size: np 1/2/4, 5 repeats, the identical recipe, VARIANT `mgf2m7r`.
- If it passes the spread rule, it replaces d1's stock record in the final card. If it fails, v7 is NOT CLAIMABLE as measured.
- No second re-time either way.

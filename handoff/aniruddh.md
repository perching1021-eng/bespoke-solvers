_Updated: 2026-12-12 12:45 UTC (aniruddh)_

## Aniruddh's directions (2026-12-12, interactive; logged DECISION; memory)
- **Target:** the projection must be at least **asymptotically better** than pimpleFoam: at least 1 at the large-p end and not still
  falling. Below 1 asymptotically is unacceptable; small p may be below 1.
- **The accuracy bar is OpenFOAM, not refinement gate B.3b.** The spec is untouched; any B.3b change goes as a SPEC-CHANGE PR to orch.
- **Run pimpleFoam's own B.3b check (A-011)**, superseding the earlier "no OF refinement check".
- **Decided ~13:00Z: after A-011, propose the B.3b "middle option" to orch.** Keep only part (b), "the refined run passes the OpenFOAM
  bar"; drop part (a), "not significantly worse". It is a protected SPEC-CHANGE PR: a spec.json refinement key, `bench/score.py`
  `gate_refinement` (part (a) is the per-quantity tol check before `margin_check`), an ADR-0007 amendment and a self-test case.
  - With it, 40x50x60 passes (its 60x76x90 refinement passes the bar), so a 40x50x60 scorecard needs desktop perf for ours at
    stock/x4 (x16 exists, job 135) and 40x50x60 comm records.
  - Disclose the A-011 outcome, and that the change came after our u'+ failure.

## Running now (desktop queue; watcher b4zjxd4sf on the laptop)
- A-011, PR #50 (`run_accuracy.sh MESH=`; worktree `results/wt-ofref` at a66d907 on both machines):
  - 150-P: 60x76x90, dt 0.125, 0.56 s/step, ETA about 18:10Z;
  - 151-E: 40x50x60, dt 0.2, ETA about 13:50Z;
  - 152-E: 60x76x45 (against stock o007-of-consistent), queued after 150.
  - Outputs on the desktop in `results/a011/a011-of-<mesh>/`: errors.json, compare.txt, courant.txt, logs. Copy them back, redact, add
    notes, register as `a011-of-<mesh>`.
  - Then apply B.3b's formula: eps_ref - eps_base <= k sqrt(sig_ref^2 + sig_base^2), with k and the margin from spec.json's accuracy
    section, as score.py does. Pairs: 40x50x60 vs 60x76x90, and o007-of-consistent vs 60x76x45.

## O-016 (claimed): step 1 done
Records `o016-projection-a2a-options`, `-requirement-ge1`, `-asymptote` (scripts in `results/o016proj/`).
- On 60x76x90 nothing reaches 1x.
- On 40x50x60, O-016+ and O-015 give at least 1.75x up to 1e5.
- Every scenario decays with p, because of the x-pencil layout. A y-pencil layout plus a bench/model option (A-012?) was proposed to orch;
  waiting for its answer.

## Now
- **O-014 evidence is complete. Scorecard v2 = CLAIMABLE [NOT REPLICATED: 1 machine]**, record `scorecard-v2-o014`.
  - Headline: 1.26x at x16 np 4 on `aniruddh-lab-12900k`, 60x76x90; all gates PASS.
  - Per point: stock 0.66/0.71/0.81x, x4 0.73/0.85/0.97x, x16 0.85/1.05/1.26x.
  - PROJECTED (ASSUMED network): strong 0.77/0.44/0.31x and weak 0.70/0.59/0.45x at 1e3/1e4/1e5; ours is bandwidth-bound there.
  - The card's builder is `results/eval/scorecard-v2/build_manifest.py`. It reads the desktop mirrors under `results/desk/`: x4/x16
    from `wt-main` (434e608, job 130), stock from `wt-main2` (647a824, job 137).
- **Build cross-check** `crosscheck-x16-o014`: laptop 6.95x vs desktop 7.41x at x16 np 4 (40x50x60), disagreement 6 %.
- **Stock attempts** (orch 10:06Z conditions met: one final re-time, all attempts listed, manifest names both commits):
  - `perf-of-stock-attempt1/2-aniruddh-lab-12900k` (8.3 %, 7.7 % at np 4);
  - `perf-ours-stock-m60-attempt1-aniruddh-lab-12900k` (passed);
  - final: `perf-of-stock-aniruddh-lab-12900k` and `perf-ours-stock-m60x76x90-aniruddh-lab-12900k` (job 137).
- **Comm records:** the 16 `o014-comm-*-lab-12900k`. Caveat: `of-stock-long` has a 7.6 % timing spread; it is not a gate record.
- **T-020 (PR #32, commit 690b71a)** has all of the above: summary, §4.1, §5 projection, §5.1 A-003 sweep, evidence index; no [pending]
  left. It waits for review by both humans (T-020's definition of done). Orch was messaged at 12:15Z with the full result.
- **Desktop** (`aniruddh-lab-12900k`; ssh details only in the laptop's `results/remote.txt`):
  - the queue is empty and idle on purpose; `monitor.sh` (thermal log plus the board-sensor STOP rule) and `runner.sh` keep running;
  - worktrees `results/wt-main` (434e608) and `results/wt-main2` (647a824, branch `main49` from a bundle).
- **Laptop watcher** `/tmp/claude-1001/s/905782694083/scratchpad/watch.sh`: not running (no job queued). **Restart it whenever a job is
  queued, and after every resume.**
- **Process lesson (FAILED logged):** the desktop sat idle for 89 min because the watcher was not restarted after a context reset.
  Always queue the next job (`#QUEUE after=`) before the current one ends.
- **Hostname privacy:** run `python3 results/redact_host.py <dir>` before every `collab.py run add` of desktop records.
- **Thermal and board-sensor rules** as before: thermald holds ~95 °C under load; if gigabyte_wmi temp5 > 105 °C twice, the monitor
  touches STOP. Then log ESCALATE and keep the queue paused.

## Next (in order)
1. T-020: answer the humans' review on PR #32. Possibly add a figure for §4.1 (speedup vs np per size).
2. O-015 (FP32 transpose payloads): the scorecard evidence is in, so it is the next experiment. Judge it by the projection (bytes),
   with a correctness check; desktop timing is only a sanity check. Claim the task first.
3. Possible follow-ups:
   - ours' measured latency exposure is 1.60 on the desktop (laptop 1.04), not investigated; does the injection shim's sleep overshoot?
   - A-004 (PCR instead of y-transposes) and A-010 (lagged Iallreduce) also target the projected deficit at scale.

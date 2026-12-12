_Updated: 2026-12-12 14:50 UTC (aniruddh)_

## Orch 13:33Z (Aniruddh via orch): O-017 LAYOUT STUDY is my main task (claimed; subsumes A-012)
- Find a decomposition + pressure solve that projects asymptotically >= pimpleFoam (strong and weak). Candidates: y-pencils px x 1 x pz;
  3D blocks + distributed tridiagonal in y (A-004); halo-only multigrid pressure, warm-started; node-aware hybrids; whatever /scout finds.
- Method: /scout first; asymptotic table on paper; ONE protected bench/model PR (as-built rows reproduce v2 + sens-bw2x exactly); project
  1e3-1e6, strong+weak, 60x76x90 and 40x50x60, with/without O-016/O-015; two network scenarios (injection; bisection-limited a2a ~p^-1/3).
  Deliverable docs/reports/layout-study.md + ADR (supersedes ADR-0006 x-pencils) as a separate PR if the layout changes.
- My dates sent to orch (13:45Z msg): scouting + paper table Sun ~06:00Z; model PR Sun ~14:00Z; study note + ADR PR Mon ~10:00Z.
- ASSUMPTION sent: halo-only MG iteration growth from pimpleFoam GAMG counts in our logs (np 1-16) + a literature law, with sensitivity.
- O-016: deferred (stays claimed), built after the O-017 recommendation or in gaps. T-020 "Next" line added (42e4be3, PR #32).
- Orch 13:21Z: any B.3b change = separate SPEC-CHANGE PR; report shows scorecard under current and changed rules side by side, stating
  the change came after v2 was seen. #50 review note: show each mapped run's averaging starts after its own transient.

## O-017 status (14:50Z)
- PR #51 (kb scouting) merged. PR #52 (protected bench/model options) has CHANGES REQUESTED by orch at 14:06Z; all 4 fixes are pushed
  (a633151) and orch has been messaged. Regression: the v2 card and sens-bw2x are byte-identical (diff against results/eval/scorecard-v2).
- Records: o017-layout-projection (SUPERSEDED: infeasible y-pencil grids) and o017-layout-projection-v2 (scripts results/o017proj-v2/layouts.py).
- Finding: every FFT-transpose layout inherits the Ny*min(Nx,Nz) cap and thinning; only halo-only multigrid is flat. On 60x76x90 with
  O-016+, multigrid is >= 1 iff F <~ 6.7 (F = MG cost / direct-solve cost); on 40x50x60, F <~ 30.
- Proposed to orch, waiting for its answer: (a) a single-node MG prototype task to measure F; (b) the O-016 build; (c) the layout
  decision once F is known. Hold the "asymptotically >= 1" reading until orch puts it to Aniruddh.
- Still to write: docs/reports/layout-study.md (asymptotic table incl. a line-free FFT row, projection tables, recommendation).

## A-011 status
- Records a011-of-40x50x60 and a011-of-60x76x45. B.3b on OF's stock pair (40x50x30 -> 60x76x45) PASSES (a) and (b) (results/a011/b3b.py).
- Pending: d1 OF 60x76x90 (~18:05Z) -> make_record.py + b3b.py on the 40x50x60 -> 60x76x90 pair -> message orch -> middle-option PR.

## Machines (5 lab desktops, same model; ids aniruddh-lab-12900k[-2..-5]; hosts only in results/remote.txt)
- All links 1 GbE (1000 Mb/s measured): NO multi-node runs. Use: replication + parallel accuracy runs.
- Each has results/queue (runner.sh, monitor.sh), worktrees wt-main3 (2e221aa) and wt-ofref (a66d907). -3 has no gcc/git/pip.
- **-3 is OUT:** board sensor temp5 hit 107 C under one 8-rank OF run (others 52-98 C). Queue STOPped, run killed, FAILED + ESCALATE logged.
- Killing a queue job: runner does not setsid; kill the job pid AND prterun (OpenMPI 5), never `pkill -f run_accuracy.sh` over ssh (kills
  your own ssh shell).
- results/redact_host.py now maps admin-55/56/59/66/69 and 10.81.30.x to the machine ids. Run it before every `run add`.
- Watcher: /tmp/claude-1001/s/905782694083/scratchpad/watch5.sh (d1, -2, -4, -5). Restart after every wake/resume.
- Machine files: branch aniruddh/O-014-lab-machines-2-5 (2e221aa), no PR yet; add T-008 ceilings (records t008-*-lab-12900k-$k,
  outputs results/t008-$k on each machine) then PR (docs only, author merges after CI).

## Running now (UTC)
- d1: 150-P OF 60x76x90 (ETA ~18:05Z), 151-E OF 40x50x60 (ETA ~13:55Z); then 160-X ours 40x50x60 perf (stock/x4/x16, wt-main2).
- -2: 152-P OF 60x76x45 (ETA ~14:30Z); then 200-X T-008, 210-X perf (OF, ours 60x76x90, ours 40x50x60).
- -4, -5: 200-X T-008 done 13:33Z; 210-X perf running (~70 min).
- A-011 outputs: results/a011/a011-of-<mesh>/ on each machine (errors.json, compare.txt, courant.txt, logs). Copy back, redact, notes,
  register a011-of-<mesh>; B.3b formula on pairs 40x50x60 vs 60x76x90 and o007-of-consistent vs 60x76x45; then the middle-option
  SPEC-CHANGE PR (keep part (b) only; disclose A-011 and that it followed our u'+ failure).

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
- **Laptop watcher:** see Machines above (watch5.sh). **Restart it whenever a job is
  queued, and after every resume.**
- **Process lesson (FAILED logged):** the desktop sat idle for 89 min because the watcher was not restarted after a context reset.
  Always queue the next job (`#QUEUE after=`) before the current one ends.
- **Hostname privacy:** run `python3 results/redact_host.py <dir>` before every `collab.py run add` of desktop records.
- **Thermal and board-sensor rules** as before: thermald holds ~95 °C under load; if gigabyte_wmi temp5 > 105 °C twice, the monitor
  touches STOP. Then log ESCALATE and keep the queue paused.

## Next (in order; orch 13:33Z)
1. O-017: /scout the candidates (kb/techniques cards, verified sources), then the paper asymptotic table, then the bench/model PR.
2. In between, when A-011 jobs end: evaluate B.3b (pairs above), register records, then the middle-option SPEC-CHANGE PR.
3. When the T-008 records from -2/-4/-5 are in: machine files PR; replication evidence for the next scorecard.
4. O-016 build after the O-017 recommendation (or in gaps). T-020 (PR #32) waits for the humans' review.
5. Follow-ups: ours' latency exposure 1.60 on the desktop (laptop 1.04) not investigated; A-010 (lagged Iallreduce).

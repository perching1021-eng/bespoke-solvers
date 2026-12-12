_Updated: 2026-12-12 16:20 UTC (aniruddh)_

## Standing directions (Aniruddh, interactive 2026-12-12; logged; in memory)
- **No computational runs on the laptop** (~15:15Z). Every solver/OpenFOAM run, A/B, benchmark, mpicount and test sweep (ctest too, the
  conservative reading) goes to a lab desktop via its queue. Light work only on the laptop (edit, git, small scripts, compare.py).
- **Target:** the projection must be at least **asymptotically better** than pimpleFoam (≥ 1 at large p and not still falling).
- **The accuracy bar is OpenFOAM, not B.3b.** He told me "go with the middle option after the openfoam result" (B.3b: keep part (b),
  drop part (a)). **Orch 14:50Z: hold any B.3b SPEC-CHANGE until Aniruddh answers orch**, even after the 60x76x90 OF run. I told orch I
  will only *draft* it (no PR) until then.

## Order (orch 14:50Z, accepted)
1. **O-016 build + accuracy A/B** (gates the multigrid route). ← in review; follow-up running
2. Then a new experiment task for the **multigrid prototype** (I write it; draft at
   /tmp/claude-1001/s/905782694083/scratchpad/task-mg.md: y-line zebra smoother, x/z semi-coarsening, warm start, F at matched accuracy,
   60x76x90 + 40x50x60). Its break-even depends on O-016's outcome: F ≲ 6.7 with O-016, ≲ 1.9 without. Waiting for orch's call on O-016.
3. Layout/ADR decision once F is known. No ADR before that. "Asymptotically ≥ 1" reading: orch is putting it to Aniruddh.

## O-016 (task in review; PR #56, code; branch aniruddh/O-016-pressure-once: b243259 code, 54a268c + 2a8eeb2 kb)
- `time.pressure_stages=all|last`, `time.pressure_guess=previous|extrapolated|zero`; default all; ctest 12/12; test_m3 last.
- Records: `o016-mpicount-all/-last` (a2a 12 -> 4 exactly, halo exchanges 10 -> 6, halo bytes x0.648) and `o016-ab-m60x76x90`.
- Projection with measured comm only: +55 % strong / +50 % weak at 1e4 (results/o016/project_measured.py; PROJECTED).
- **A/B verdict: not adopted as specified.** previous passes ADR-0003 but U+ shifts 2.6 sigma_comb (towards DNS; Re_tau 399.7 -> 391.1);
  zero rejected (uv+ 4x worse); extrapolated rejected (unstable at CFL 1). Same-build `all` rerun reproduces v1 to <= 0.003.
- Orch messaged ~16:15Z with options (i) accept with a known O(dt) shift, (ii) last at a smaller CFL, (iii) keep all. Waiting for its call.
- **Running on lab-2 (queue, slot X):** 230-X-o016-timers-m2 (all vs last timers, 60x76x90 stock/x4/x16, np 1/2/4 x5; outputs
  ~/bespoke-solvers/results/o016-timers; started 16:07Z, ~35 min), then **240-X-o016-cfl05-m2** (all + last/previous at time.cfl 0.5,
  37846 steps, outputs results/o016/cfl05-{all,previous}; ETA ~17:10Z). Evaluate with `python3 -I results/o016/eval.py <dirs>` after
  copying back to results/o016/m2/ (exclude restart.bin), then compare the last-all shift at CFL 0.5 with the one at CFL 1 (U+, Re_tau).
- Timer records to register as `o016-timers-<mode>-<size>-m60x76x90-lab-12900k-2` (redact hosts first; record dirs under
  results/o016-timers/<mode>-<size>/record on lab-2).

## A-011
- Records a011-of-40x50x60, a011-of-60x76x45. B.3b on OF's stock pair passes (a) and (b).
- **Running:** d1 150-P OF 60x76x90 (ETA ~18:05Z), lab-4 duplicate 150-P-a011-of-60x76x90-m4 (started 14:46Z, ETA ~18:10Z).
  Then make_record.py + b3b.py on 40x50x60 -> 60x76x90 (and the two-run spread), message orch. SPEC-CHANGE: draft only (see above).

## O-014 replication
- T-008 records for -2/-4/-5 registered (`t008-*-lab-12900k-{2,4,5}`): all within ~1 % of d1. Machine files merged (PR #54); PR #55
  corrects -4's board temperature (it levels off at 98 C like d1/-2, not ~52 C).
- Perf series copied back (not registered yet; for scorecard v3, "replicated on identical machines"):
  results/lab{2,4,5}/perf/perf-aniruddh-lab-12900k-$k{,-m60x76x90}/{of,ours}-{stock,x4,x16}; comm40-4 records still on lab-4.

## Machines (ids aniruddh-lab-12900k[-2..-5]; hosts only in results/remote.txt)
- All links 1 GbE: no multi-node. Use for replication + parallel runs. Code goes as git bundles (no remotes): results/o016.bundle.
- -3 and -5 OUT of long loaded runs (board temp5 > 105 C); ESCALATE logged. d1/-2/-4 sit at 96-98 C under 8 ranks.
- Killing a queue job: kill the job pid AND prterun. Redact hosts (results/redact_host.py) before every run add.
- Watcher: /tmp/claude-1001/s/905782694083/scratchpad/watch5.sh (d1, -2, -4); restart after every wake/resume.

## Other open
- T-020 (PR #32) waits for the humans' review. O-017 report draft merged (#53); bench/model options merged (#52).
- Follow-ups: ours' latency exposure 1.60 on the desktop (laptop 1.04) not investigated; A-010 (lagged Iallreduce).

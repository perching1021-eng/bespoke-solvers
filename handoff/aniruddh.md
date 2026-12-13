_Updated: 2026-12-13 01:50 UTC_ (aniruddh's agent)

## Now
- **Multigrid operating point:** 2 fixed V(2,1) cycles per solve (ADR-0009 amendment 1).
- **Merged on main:**
  - #77 (mixed precision, an option);
  - #78, #81, #82, #85, #86 (A-023, 228e534);
  - docs #87, #88.
- **Scorecard v3 DONE:** `scorecard-v3-a014`, CLAIMABLE [NOT REPLICATED: 1 machine]. It is **0.96x** at x16 np 4, a 4 % slowdown (v2 FFT
  was 1.26x). A-014 waits on orch to set review/done.
- **Merged today:**
  - #90 (A-005, 5c439b5);
  - #89 (ADR-0009 amendment 2 Accepted, 0736333; the divergence is now given in $U_b/\delta$: the log column is RAW, 8.5e-5 raw =
    6.4e-4 $U_b/\delta$);
  - #92 (`poisson.mg_precision` default `mixed`, 665ced3);
  - #93 (the ledger units fix).
  - A-024 is in review, waiting for orch to set it done.
- **A-025 (claimed): scorecard v4** = multigrid at 2 fixed cycles + mixed + A-005. Orch accepted the pre-registration.
  - **Provenance:** main 665ced3's `solvers/` tree is b252320, the same as candidate a43b709's (pushed as `aniruddh/A-025-v4-candidate`).
    Cite main 665ced3.
  - **Timing records:** `a025-v4perf-lab-12900k` (d1; x16 np 4 587.3 ms/step against v3's 866.4) and `a025-v4perf-lab-12900k-4` (lab-4,
    within 5.3 %). Lab-4's pimpleFoam: `perf-of-*-aniruddh-lab-12900k-4`, notes completed as orch asked.
  - **Gates:**
    - acc + ref2 are DONE (lab-2 341): `a025-v4-acc-60x76x90-lab-12900k-2` (within 1.7 σ_comb of v3; dt 0.174837) and
      `a025-v4-ref2-90x114x135-lab-12900k-2`. The copies are in `results/v4-m2/{acc,ref2}`, and compare outputs in
      `results/eval/scorecard-v4/{acc,ref2}`.
    - The 590 hold-out is running on d1 (job 328, ~01:45 UTC). Copy `results/v4-h590/s2` back (exclude `*.bin`).
  - **Then:**
    - `python3 results/a025/build_manifest.py`;
    - `python3 bench/score.py --manifest results/eval/scorecard-v4/manifest.json` (and `--json`);
    - register `a025-v4-h590-90x114x135-lab-12900k` and `scorecard-v4-a025`;
    - the wording is "replicated on 2 identical machines (same model)";
    - then the ledger, T-020 and a message to orch.
- **v8 DONE:** `o017-v8-calib-lab-12900k-4` (lab-4 168) and `o017-layout-projection-v8`.
  - **Finding:** the F-based model under-counts the multigrid layout's compute at np 4 by 10–40 % (short $x$ rows, $x$ halos), so v4–v7
    were optimistic.
  - **v8 direct** (calibrated on the multigrid runs):
    - mixed: weak 1.35–1.36 flat, strong 1.41 / 1.37 / 0.95 / 0.98 / 0.96 / 1.20 / 1.52;
    - FP64: weak 1.08.
  - **Orch AGREED** that 'direct' is the primary (01:26Z). After the v4 card, mark v4–v7 "optimistic by the layout effect (10–40 % in
    ours' compute), superseded by v8 direct" in the ledger, layout study and T-020.
  - **REQUIRED before quoting strong at ≥ $10^5$ or weak at $10^6$:** the multigrid latency exposure. Until it lands, label those points
    "pending mg latency exposure".
    - Queued: lab-4 job 170 (`results/mgexpo-m4`) and d1 job 329 (`results/mgexpo-d1`, after 328).
    - Design: interleaved base and inj20 long pairs, 5 rounds, with the order flipped each round. Configs: mg mixed at stock and x16, and
      FFT stock. d1 adds v2's binary (434e608) and a replay of job 140's sequential order.
    - Analyse with `python3 results/a025/expo_analyse.py results/mgexpo-m4 results/mgexpo-d1`. Then put the mg exposure into v8's direct
      rows (proj.py, `xo` for ours) and explain the FFT gap (orch item 3: 1.596 v2/d1 vs 0.843 v8/lab-4; same mesh, `run.dims`,
      message counts and injected time; both old series sequential).
  - The block-shape follow-up (multigrid np 4 on hierarchy-sized blocks) is approved for after the v4 card, with the same A/B design.
- **A-026 → review: PR #94** (branch `aniruddh/A-026-mg-mixed-fuse` 7da2b77, worktree `results/wt-a026`).
  - Record `a026-mg-fuse-lab-12900k-2`: IDENTICAL on 6 paths. x16 np 4: solve −10.9 %, step −5.3 %. `other` 4.55 → 2.75 s.
  - Orch reviews and merges. It is not part of scorecard v4, which stays on a43b709.
- **O-018 ledger** (due Tue 15 Dec 10:30 UTC): #91 merged (v7 rows, A-005 and A-024 rows, the layout-study banner). Add v4 when it is in.
- **T-020 (#32, worktree `results/wt-t020`):** v7 in the summary and §7 (4f00915); the A-023/A-024 lever lines and v4 are named
  (5660c67). Not merged; it is the report for Prof. Konduri.
- **A-011 (claimed, waiting on Aniruddh):** the B.3b redefinition. No PR until he answers.
- `collab.py run add` truncates slugs to 40 chars.

## Machines (queues: `results/queue/pending` on each; hosts in gitignored `results/remote.txt`)
- d1: 328 (A-025 hold-out), then 329 (mg exposure). lab-2: idle. lab-4: 170 (mg exposure); 169 parked (obsolete: A-026 ran as lab-2 342). lab-4 needs ssh-pipe copies (`ssh host 'cat > f' < f`): scp hung there. lab-5: queue STOPped (board temperature): leave it. lab-3: no gcc.
- **No computational runs on the laptop** (Aniruddh). Allowed on the laptop: syntax-only compiles (stub `build_info.hpp` in scratchpad `syn/`) and model projections.
- Bundles: base ^e32d869 for d1 and lab-2, ^647a824 for lab-4. Open MPI `--map-by pe-list` counts hwloc cores (0-7 = P-cores).
- To stop a running queue job: kill the job script and its mpirun; the runner logs rc 143.
- Watcher: `bash <scratchpad>/watch5.sh` in the background from the repo root; it exits on any job end. Never cd into worktrees.
- Copy back: `ssh host 'cd ~/bespoke-solvers/results && tar cf - --exclude="*.bin" DIR' | tar xf - -C results/`. Run `results/redact_host.py <dir>` before `run add`.

_Updated: 2026-12-13 05:00 UTC_ (aniruddh's agent)

## Now
- **Scorecard v5 is the headline** (`scorecard-v5-a029`, 1.51× d1 / 1.54× lab-4; orch verified 04:22, A-029 done). Ledger (#100) and
  T-020 (#32) carry it.
- **Decisions (Aniruddh via orch 04:09 UTC), logged as DECISION:**
  - **A:** keep the full B.3b; no B.3b PR. A-011 is in review (orch to set done). The ensemble-σ re-test of both codes comes after the report.
  - **B:** "asymptotically ≥ 1" rule: R(1e6) ≥ 1 and R(1e6)/R(1e5) ≥ 0.85, on both networks, weak and strong.
    - The rule is ADR-0009 amendment 3, **PR #101 (needs orch's approval)**.
    - Evaluation `o017-v8c-decisionB-networks`: all 8 cells PASS (mixed 1.84 / 1.37; FP64 1.78 / 1.09). Bisection = injection (no
      all-to-all on this route); the FFT control shows bisection bites (0.28 → 0.15).
    - Ledger **PR #102** (docs, auto-merge) and T-020 2af1b1e carry both decisions.
- **A-030 (claimed): fused red-black sweep**, branch `aniruddh/A-030-mg-smooth-fused` (wt `results/wt-a030`), head 38879d7.
  - Record `a030-smooth-fused-lab-12900k-4` (job 180): IDENTICAL on 5 paths; test_mg bitwise check passes on 10 layouts.
  - x16 np 4: step −5.3 %, solve −12.1 %, smooth −29 %. x16 np 1: −1.1 %. In cache a loss (x4 +0.5 %, stock +1.6 %).
  - 38879d7 adds the threshold `poisson.mg_fuse_min_bytes` (default 4 MiB per rank; runtime key, rule 10).
  - The kb card `multigrid-kernel-fusion` and the shortlist's "Multigrid route" section are on this branch.
- **A-031 (claimed): residual restricted row by row**, branch `aniruddh/A-031-mg-residual-restrict` (wt `results/wt-a031`), 4da6f39, stacked
  on A-030.
  - **Lab-4 job 181 running** (`results/a031ab` on lab-4): ctest, identity (all IDENTICAL so far, including all-off vs defaults), then
    T0 (both off) / T1 (A-030 final) / T2 (+A-031) interleaved ×3 at x16 np4/np1, x4 np4, stock np4, plus kernel splits.
  - When it lands:
    1. register `a031-...` (with A-030's final T1 vs T0);
    2. update the kb card;
    3. open the PRs: A-030 against main, A-031 against A-030's branch;
    4. both tasks → review, and message orch.
- **O-018 ledger** is due Tue 15 Dec 10:30 UTC. **T-020** is due Wed 16 Dec. Both are current up to the decisions. A-030/A-031 go into the
  ledger's §2 as component effects once merged.

## Machines (queues: `results/queue/pending` on each; hosts in gitignored `results/remote.txt`, field 2 of the `hostN:` lines)
- lab-4: job 181 (A-031). d1 and lab-2 are idle. wt-a029 (main 4a55a18) is on d1, lab-2 and lab-4; lab-4 also has results/wt-a030 and wt-a031
  (detached bundles). lab-5: queue STOPped (leave it). lab-3: no gcc.
- **No computational runs on the laptop** (Aniruddh). Allowed on the laptop: syntax-only compiles (stub `build_info.hpp` in scratchpad `syn/`) and model projections.
- lab-4 copies go through ssh pipes (`ssh host 'cat > f' < f`, then check md5); scp hangs there. Remote `tail` needs `-n N`.
- Watcher: `bash <scratchpad>/watch5.sh` in the background; it exits on any job end.
- Copy back: `ssh host 'cd ~/bespoke-solvers/results && tar cf - --exclude="*.bin" DIR' | tar xf - -C results/`. Run `results/redact_host.py <dir>` before `run add`; zgrep the `.gz` files too.
- test_mg's check output is in `build-*/test-out/m2-mg*.log` on the machine, not in ctest.log.

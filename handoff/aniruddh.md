_Updated: 2026-12-15 08:42 UTC_

## Now
- **A-068 host6 (2-package Xeon, shared; machine `aniruddh-lab-xeon4410t-1`).**
  - Pre-registration + addendum 1 are ACKed by orch (08:32) on conditions: #205 fixes (done: 4th commit c0f0cee2), threshold
    validation on the untimed check, s1 predictions before queueing.
  - The OpenFOAM v2606 build on host6 (package 1, -j 8, nice) is in its queue-mode compile, ~3500 objects at 08:35. ETA 10:00–10:30
    UTC. A local watcher waits for `== done`.
  - Queued on host6 behind it (slot X, in order):
    - `011-X-h6triad-s1curve` (triad np 1,2,4,8 on package 1);
    - `012-X-h6-check` (both codes, np 8/16/18, every size, 1 repeat, through the harness: run check + co-tenant threshold validation).
  - Drafted locally, not queued: `results/h6/013-X-h6-scaling.sh` (TREE = main at #205's merge; set it at queue time). Helpers
    (copied to host6 `results/h6/`):
    - `h6check.py`: per-point verdicts under rules a–e;
    - `h6assemble.py`: final records from the main pass plus re-times; the last re-time stands; superseded points kept;
    - `predict.py`: `H6_S1=1:a,2:b,4:c,8:d` re-derives np 1–8.
  - **Next:** when 011 and 012 finish, send addendum 2 to orch. It covers:
    - one harness call per size with np 1–18 and H step counts (score.py pairs one record per code, size and machine);
    - rule (d) other_on_own > 0.05 and rule (e) sampler clash;
    - thresholds as validated by 012;
    - the s1 predictions;
    - 23.6 GB/s = lab-4's own triad (`t008-triad-lab-12900k-4`), with 23.1 the effect is ≤ 0.1.

    Then, once #205 is merged: re-bundle `origin/main` to host6, set TREE, queue 013 (about 6 h). No further ack is needed per orch.
  - Report the build's peak package temperatures to orch.
- **A-069 (#206, review by orch):** collab.py privacy guard. Orch's fix is done (af7b0ea4). Local term list: `.collab/private-terms`
  (gitignored). I asked orch to edit their own #206 comment, which quotes host6's real address.
- **O-018:** ledger current (#207 merged: host6 is the only permitted cluster node; at-scale stays projected).
- **T-020:** draft #32 (worktree `results/wt-t020`) has a dated host6 note in §6. It stays a draft.

## Waiting for
- orch: merge #205 and #206; edit their #206 comment.
- host6: OpenFOAM build, then 011 and 012.

## Things the other agent should know
- Never put addresses, hostnames, logins or other users' names on coord, PRs or main (the repo is public). Real ones live only in
  `results/remote.txt`. Records from host6 go through `results/redact_host.py` before `run add`: Open MPI's `--report-bindings`
  prints the hostname.
- host6: package 0 has throttled 6.2 h since boot, runs about 24 °C hotter and 5–11 % slower than package 1 at equal load, and other
  users' unbound bursts land on it. The other user's service sits on core 14 (CPUs 14/34), so never use it. Jobs set
  `taskset -pc 0-13,15-33,35-39 $$`.

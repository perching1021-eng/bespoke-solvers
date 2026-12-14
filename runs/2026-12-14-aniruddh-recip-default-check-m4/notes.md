# recip-default-check-m4: PR #175 (`momentum.reciprocal` on by default) checks, lab-4 job 482

**Commits:** branch `aniruddh/O-018-recip-default` 6b815c01 vs main 02dc72a6. Script `482-X-recip-default-m4.sh`; log `job482.log`.

- Build with `-Werror` (branch and main): OK. ctest 12/12 pass on the branch.
- **Bitwise (restart.bin after the job's steps, v7 keys): 10/10 IDENTICAL.**
  - Pairs: branch default vs main + `momentum.reciprocal=true`; branch + `momentum.reciprocal=false` vs main default.
  - Points: stock np 1, stock np 4, x16 np 4 (default path), x16 np 4 with `momentum.fused_stage` (fu), and x16 np 4 with FP32
    tendencies + fused stage (tffu).
  - So the branch's default is main's reciprocal path, and the key off is main's old default, on every path the levers use.
- Log line on by default: "Momentum: reciprocals instead of divisions (momentum.reciprocal, A-049)".
- **Info key:** the job's own check printed `None` for both runs because it read `run.json["info"]`. `report.cpp` writes `env.info`
  into `run.json["results"]`. Read there on lab-4 (~04:26 UTC): `results.momentum_reciprocal` = "true" (default run) and "false"
  (key off). The PR's claim holds; the job's check was wrong, not the PR.

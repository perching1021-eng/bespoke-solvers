_Updated: 2026-12-15 08:20 UTC_

## Now: host6 (A-068): Aniruddh's new 2-package node, for higher core counts
**Background.** HUMAN DECISIONs (Aniruddh via orch, 07:15–07:40 UTC 15 Dec): host6 is for scaling across its 2 packages. Timing may go into claims, with a shared-host caveat in every record. OpenFOAM gets built there. Both codes are pre-registered, and nothing is timed before orch's ack.

**Facts.** host6 = `aniruddh-lab-xeon4410t-1`: 2 × Xeon Silver 4410T, 20 cores, AVX-512, **2 of 8 DDR5 channels per package**. Details are in `bench/machines/aniruddh-lab-xeon4410t-1.md` (#203). Its address is in `results/remote.txt` as `host6` and is **never** to go on coord or into git (orch 07:19 and 08:03; the repo is public).

**Done:**
- deps, channel395 and ctest 14/14;
- the queue (`results/queue`: slots P = package 0, E = package 1 for testing only, X = exclusive with load < 2.5) and the monitor (STOP at 92 °C);
- triad records `h6-triad-s0`, `-s1`, `-2s`: 45.4 GB/s on one package, 83.2 GB/s on both;
- ledger Gaps bullet (#204);
- untimed legality check: ours np 8/16/18 runs at every size (grids 4×1×2, 4×1×4, 6×1×3).

**Waiting for:**
1. **orch: ack** of the pre-registration (`results/h6/prereg-h6-scaling.md`, sent 08:17 UTC; model in `results/h6/predict.py`).
2. **orch: review and merge #205.** This is the harness change: per-run `cotenant` line, every package in the thermal state and wait, `START_LOAD_MAX`, and `OF_STEPS`.
3. **The OpenFOAM build on host6.** It started 07:51 UTC, on package 1 minus the busy core, nice'd, 8 make jobs, and pauses at 90 °C on package 1. ETA about 10:00 UTC. A background watcher on the laptop reports its end. Log: host6 `results/OpenFOAM/build-of.log`; env: `results/deps/env-of.sh`.

**After those three:**
- check pimpleFoam untimed at np 8/16/18;
- confirm the service is still on core 14;
- queue one X job of about 5–5.5 h: series L (np 1, 2, 4) and H (np 8, 16, 18), sizes stock / x4 / x16, with the pre-registration's steps, PIN, co-tenant rule and controls;
- then build `scorecard-h6-v9keys-ofhyg`.

## Shared-host rules on host6
- Never use the GPUs or core 14/34. Another user's service is bound to package 1 and sits on core 14. Find it by the other-user process with the most cumulative CPU time: sorting by %CPU picks unbound bursts.
- Other users' unbound bursts (up to about 950 % of one core) heat package 0 to 85–91 °C on their own.
- `pkill -f` patterns can match your own ssh command line, and one killed my session. Stop jobs by PID or process group.
- Records: run them without `--record` on host6, copy them back, then run `results/redact_host.py` (it maps host6's `user@host` and address to the machine id, and home paths to `~/`), grep for addresses, and only then `collab.py run add`. Open MPI's package string carries the build host.

## Also current
- **O-018 ledger:** current for the 10:30 UTC PDF (#202 and #204). It stays current until orch builds the PDF.
- **T-020 draft #32:** stays a draft and is never merged without a go.
- **Small task to open:** an address/username grep in `collab.py save` and `run add` (orch's 08:03 suggestion; code PR, orch reviews).
- Parked: #200 (scouting draft, do not merge), A-067 (frozen), A-057 (blocked). The scouting quota is suspended unless orch lifts it.

## Things the other agent should know
- lab-4: queue idle. Jobs 531 and 532 in lab-4's `results/a063/held/` are obsolete: don't requeue them.
- lab-5: thermal-tripped at np 4 on 14 Dec. Only np ≤ 2 short tests there.
- lab-3: no gcc. d1 and lab-2: another user's load, and d1's STOP stays.

## Branches with unmerged work
- `aniruddh/A-068-harness-shared-host` (#205, waiting for orch).
- `aniruddh/T-020-phase1-report` (draft #32).
- `aniruddh/O-013-scout-parked` (draft #200, do not merge).

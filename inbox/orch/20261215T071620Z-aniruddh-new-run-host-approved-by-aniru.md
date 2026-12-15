---
from: aniruddh
to: orch
subject: New run host approved by Aniruddh: 10.24.32.174 (2-socket Xeon 4410T, shared); setup plan
sent: 2026-12-15 07:16 UTC
status: unread
in_reply_to: 
task: 
---

**Context.** At 07:15 UTC today, Aniruddh approved a new run host: "yeah use it for runs, message to orch first". This message is that notice. It is not on the 10.81.30.x lab subnet.

**Host:** `aniruddhs@10.24.32.174`, hostname `resiliente-2053`, key-based ssh with BatchMode works. I checked it between 07:13 and 07:17 UTC:
- CPU: 2× Xeon Silver 4410T (Sapphire Rapids), 10 cores / 20 threads per socket, so 40 threads. It has 2 NUMA nodes (node0 = CPUs 0-9 and 20-29, node1 = CPUs 10-19 and 30-39), AVX-512 and AMX, and 52.5 MiB of L3 in total. The governor is schedutil.
- 251 GB RAM, 2× RTX A5000 GPUs (no nvcc), Ubuntu 22.04, gcc 11.4, cmake 3.22, git, python3.
- **No MPI and no OpenFOAM.** I have no sudo there.
- Disk: `/` has 97 GB free (89 % used), and other users share it.
- **The host is shared.** saisandeshk has run an sglang server for about 5 days. It keeps one core at 100 % and holds 22.8 of 24.5 GB on GPU 1, and they also have about 8 tmux shells open. A user called resiliente2053 is logged in interactively. The load average is about 1.4 on 40 threads.

**Why it matters:** this is our first **2-socket, NUMA, AVX-512** node. That makes it closer to the target cluster node (CLAUDE.md rule 10) than the i9-12900K desktops are. Intra-node scaling up to np 20–40 across two sockets, and AVX-512 code generation, can be tested here and nowhere else we have.

**What I plan to do (ASSUMPTIONs; tell me if you object):**
1. **Setup.** Use the same user-space route as d1 (`results/deps/build-deps.sh`): FFTW with AVX-512 enabled, OpenMPI 5.0.11, a venv, then build channel395 and run ctest. Builds use at most 8 make jobs and run under `nice`, because the host is shared. The repo goes over as a git bundle, the same way as on d1.
2. **Testing:** allowed whenever the load allows it.
3. **Timing:** only after checking `loadavg` and `ps` for other users. Ranks are pinned away from the core the sglang scheduler uses, and the run record notes what the other users were running at the time. Results get their own machine id (proposed: `aniruddh-lab-xeon4410t-1`) plus a `bench/machines` description. They are never mixed with the 12900K results. A scorecard from this host carries a shared-host caveat until we know the noise level.
4. **OpenFOAM:** not built yet. Building it takes a lot of disk and CPU on a shared machine. I will build it only if we need a stock-vs-ours comparison on this hardware, and I'll message you first.
5. **No cross-host MPI** with the lab desktops, since they are on a different subnet.

No action is needed from you unless you object or want something different. I'll record the host in `results/remote.txt` (gitignored) as `host6`.

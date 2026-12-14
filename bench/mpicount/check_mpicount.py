#!/usr/bin/env python3
"""Test mpicount: exact counts on a known pattern, and that injected latency shows up in wall time."""
import json, os, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIB, APP = HERE / "libmpicount.so", HERE / "test_mpicount"
MPIEXEC = os.environ.get("MPIEXEC", "mpiexec")
FLAGS = os.environ.get("MPIEXEC_FLAGS", "--oversubscribe").split()


def run(iters, delay_us=0):
    d = tempfile.mkdtemp(prefix="mpicount-")
    env = dict(os.environ, LD_PRELOAD=str(LIB), MPICOUNT_DIR=d, MPICOUNT_DELAY_US=str(delay_us))
    subprocess.run([MPIEXEC, "-n", "2", *FLAGS, str(APP), str(iters)], env=env, check=True,
                   capture_output=True, text=True)
    return json.loads((Path(d) / "mpicount.json").read_text())


j = run(10)
f = j["functions"]
assert j["ranks"] == 2
assert f["Isend"]["calls"]["mean"] == 10 and f["Isend"]["bytes"]["mean"] == 10 * 800, f["Isend"]
assert f["Irecv"]["calls"]["mean"] == 10
assert f["Allreduce"]["calls"]["mean"] == 10 and f["Allreduce"]["bytes"]["mean"] == 80
assert f["Alltoall"]["calls"]["mean"] == 1 and f["Alltoall"]["bytes"]["mean"] == 16   # 4 ints to 1 peer
assert f["Barrier"]["calls"]["mean"] == 1 and f["Waitall"]["calls"]["mean"] == 11   # 10 halo + the A-056 self pair
assert "Send" not in f
assert f["Issend"]["calls"]["mean"] == 1 and f["Issend"]["bytes"]["mean"] == 4, f["Issend"]   # O-008 wrappers
assert f["Probe"]["calls"]["mean"] == 1 and f["Ibarrier"]["calls"]["mean"] == 1 and f["Waitany"]["calls"]["mean"] == 1
assert f["Scan"]["calls"]["mean"] == 1 and f["Scan"]["bytes"]["mean"] == 8
assert f["Recv"]["calls"]["mean"] == 1 and f["Wait"]["calls"]["mean"] == 1
assert f["Probe"]["category"] == "probe" and f["Ibarrier"]["category"] == "collective"
# A-056: the self-send pair and the MPI_PROC_NULL send are not messages (Isend and Irecv keep their 10 calls); in-place collectives
assert f["Self_send"]["calls"]["mean"] == 1 and f["Self_send"]["bytes"]["mean"] == 8 and f["Self_send"]["category"] == "p2p_self"
assert f["Self_recv"]["calls"]["mean"] == 1 and f["Null_p2p"]["bytes"]["mean"] == 0
# A-065: the Sendrecv pair. Rank 0 sends 40 B (Sendrecv) and receives from MPI_PROC_NULL (Null_p2p); rank 1 sends to MPI_PROC_NULL
# (Null_p2p) and receives 40 B (Sendrecv_recv). Before the fix rank 1's receive was a no-op with no bytes, and no Sendrecv_recv existed.
assert f["Null_p2p"]["calls"]["mean"] == 2, f["Null_p2p"]                         # the A-056 Send to MPI_PROC_NULL + one side each
assert f["Sendrecv"]["calls"]["max"] == 1 and f["Sendrecv"]["calls"]["mean"] == 0.5 and f["Sendrecv"]["bytes"]["max"] == 40, f["Sendrecv"]
assert f["Sendrecv_recv"]["calls"]["mean"] == 0.5 and f["Sendrecv_recv"]["bytes"]["max"] == 40, f.get("Sendrecv_recv")
assert f["Sendrecv_recv"]["category"] == "p2p_recv"
assert f["Allgather"]["bytes"]["mean"] == 8, f["Allgather"]                       # own block: 2 ints, from the receive side
assert f["Gather"]["bytes"]["mean"] == 6 and f["Gather"]["bytes"]["max"] == 12, f["Gather"]     # root 0 (in place), other 12
assert f["Scatter"]["bytes"]["mean"] == 6 and f["Scatter"]["bytes"]["max"] == 12, f["Scatter"]  # root 0 (in place), other 12
base = run(2000)
slow = run(2000, delay_us=20)
# per iteration: Isend pays alpha, Allreduce pays alpha*ceil(log2 2)=alpha -> ~2*2000*20us = 80 ms
inj = slow["totals_per_rank"]["injected_delay_s"]["mean"]
assert abs(inj - 0.0805) < 0.01, inj
extra = slow["totals_per_rank"]["wall_s"]["mean"] - base["totals_per_rank"]["wall_s"]["mean"]
assert extra > 0.05, extra
print(f"check_mpicount: passed (injected {inj*1e3:.1f} ms, wall +{extra*1e3:.1f} ms)")

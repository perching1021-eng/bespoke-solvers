#!/usr/bin/env python3
"""Run a command with transparent huge pages disabled for it and every process it starts (perf_channel395.sh RUN_PREFIX; A-059, v9
attempt 2). prctl(PR_SET_THP_DISABLE, 1) is per process, inherited across fork and kept across execve, so mpirun and its ranks get no
huge pages whatever /sys/kernel/mm/transparent_hugepage/enabled says. No root needed. Check: AnonHugePages 0 in the run's samples.txt
(bench/sample_run.sh). Usage: python3 bench/nothp.py command args..."""
import ctypes
import os
import sys

PR_SET_THP_DISABLE, PR_GET_THP_DISABLE = 41, 42
if len(sys.argv) < 2:
    sys.exit(__doc__)
libc = ctypes.CDLL(None, use_errno=True)
if libc.prctl(PR_SET_THP_DISABLE, 1, 0, 0, 0) != 0 or libc.prctl(PR_GET_THP_DISABLE, 0, 0, 0, 0) != 1:
    sys.exit(f"nothp: prctl(PR_SET_THP_DISABLE) failed: {os.strerror(ctypes.get_errno())}")
os.execvp(sys.argv[1], sys.argv[1:])

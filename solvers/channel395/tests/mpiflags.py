"""A-066 (F1): the launcher flags of the Python tests. ctest sets MPIRUN_FLAGS (possibly empty: CMake picks the launcher's own flag,
CH395_MPI_OVERSUBSCRIBE). Run by hand with it unset: Open MPI gets its oversubscribe option (more ranks than cores), any other
launcher none (MPICH's Hydra oversubscribes by default and does not know Open MPI's options)."""
import os
import re
import subprocess


def mpirun_flags(mpirun):
    v = os.environ.get("MPIRUN_FLAGS")
    if v is not None:
        return v
    try:
        p = subprocess.run([mpirun, "--version"], capture_output=True, text=True, timeout=60)
        text = p.stdout + p.stderr
    except (OSError, subprocess.TimeoutExpired):
        text = ""
    return "--map-by :OVERSUBSCRIBE" if re.search(r"open mpi|openrte", text, re.I) else ""

# shellcheck shell=bash
# A-066 (F1): sourced by the test scripts. ctest sets MPIRUN_FLAGS (possibly empty: CMake picks the launcher's own flag,
# CH395_MPI_OVERSUBSCRIBE). Run by hand with it unset: Open MPI gets its oversubscribe option (more ranks than cores), any other
# launcher none (MPICH's Hydra oversubscribes by default and does not know Open MPI's options).
if [ -z "${MPIRUN_FLAGS+x}" ]; then
  if ${MPIRUN:-mpirun} --version 2>&1 | grep -qiE "open mpi|openrte"; then MPIRUN_FLAGS="--map-by :OVERSUBSCRIBE"; else MPIRUN_FLAGS=""; fi
fi

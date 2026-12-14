cmake_minimum_required(VERSION 3.20)
project(ch395 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release CACHE STRING "" FORCE)
endif()

option(CH395_NATIVE "Compile with -march=native" ON)
option(CH395_WARNINGS_AS_ERRORS "Treat warnings as errors (CI)" OFF)
set(CH395_MPIEXEC_PREFLAGS "" CACHE STRING "Extra mpiexec flags for tests, e.g. --oversubscribe")

find_package(MPI REQUIRED COMPONENTS CXX)
# A-066 (F4): OpenMP threads only the ch395 tool's triad benchmark (and Env's omp_get_max_threads). The solver has no threaded code:
# it runs one thread per MPI rank and uses '#pragma omp simd' hints, compiled with -fopenmp-simd (no runtime). So ch395_core links
# OpenMP privately and channel395's own sources are not compiled with -fopenmp.
find_package(OpenMP REQUIRED COMPONENTS CXX)

set(CH395_FLAGS -Wall -Wextra -Wpedantic)
if(CH395_WARNINGS_AS_ERRORS)
  list(APPEND CH395_FLAGS -Werror)
endif()
if(CH395_NATIVE AND CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
  list(APPEND CH395_FLAGS -march=native)
endif()
# `#pragma omp simd` in the solver's kernels (A-005) without the OpenMP runtime: GCC, Clang and Intel's LLVM compiler honour it under -fopenmp-simd
set(CH395_OMP_SIMD "")
if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang|IntelLLVM")
  set(CH395_OMP_SIMD -fopenmp-simd)
endif()

# --- build provenance baked into the binary (ends up in run.json)
execute_process(COMMAND git describe --always --dirty --abbrev=10
                WORKING_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}
                OUTPUT_VARIABLE CH395_GIT OUTPUT_STRIP_TRAILING_WHITESPACE ERROR_QUIET)
if(NOT CH395_GIT)
  set(CH395_GIT "unknown")
endif()
string(TOUPPER "${CMAKE_BUILD_TYPE}" _bt)
string(REPLACE ";" " " CH395_FLAGS_STR "${CH395_FLAGS}")
set(CH395_BUILD_FLAGS "${CMAKE_CXX_FLAGS} ${CMAKE_CXX_FLAGS_${_bt}} ${CH395_FLAGS_STR}")
set(CH395_COMPILER "${CMAKE_CXX_COMPILER_ID} ${CMAKE_CXX_COMPILER_VERSION}")
configure_file(src/core/build_info.hpp.in ${CMAKE_CURRENT_BINARY_DIR}/generated/build_info.hpp @ONLY)

# --- core library (grows one module at a time: add src/<module>/*.cpp here)
add_library(ch395_core
  src/core/config.cpp
  src/core/log.cpp
  src/core/timer.cpp
  src/core/env.cpp
  src/core/report.cpp
  src/core/triad.cpp)
target_include_directories(ch395_core PUBLIC src ${CMAKE_CURRENT_BINARY_DIR}/generated)
target_link_libraries(ch395_core PUBLIC MPI::MPI_CXX PRIVATE OpenMP::OpenMP_CXX)
target_compile_options(ch395_core PRIVATE ${CH395_FLAGS})

add_executable(ch395 src/main.cpp)   # infrastructure tool: --mode info | triad
target_link_libraries(ch395 PRIVATE ch395_core)
target_compile_options(ch395 PRIVATE ${CH395_FLAGS})

# --- the channel395 solver (salvaged 2026-12-11 from the previous attempt; see README.md)
#     src/core/{decomp,comm,field,fieldio,transpose,poisson_fft}: reusable structured-grid plumbing
#     src/case/: what is specific to channel395 (grid, operators, RK3, WALE, forcing, statistics)
find_path(FFTW3_INCLUDE_DIR fftw3.h REQUIRED)
find_library(FFTW3_LIBRARY fftw3 REQUIRED)
find_package(Python3 REQUIRED COMPONENTS Interpreter)
add_library(chan_solver
  src/core/decomp.cpp src/core/comm.cpp src/core/fieldio.cpp src/core/transpose.cpp src/core/poisson_fft.cpp src/core/poisson_mg.cpp src/core/procgrid.cpp
  src/case/grid.cpp src/case/pressure.cpp src/case/channel.cpp src/case/channel_rhs.cpp src/case/channel_sgs.cpp src/case/stats.cpp)
# GCC only (tested with GCC 15.2): its PRE pass blocks vectorising the third `omp simd` loop of Channel::rhs ("latch block not empty");
# off for that one file, all three vectorise (A-005, record a005-rhs-split-lab-12900k-4; results bitwise unchanged against main). Off for
# the whole solver it slows WALE by ~24 %, so it is scoped to the file. Other compilers do not get it: they keep the portable `omp simd`
# loops (with GCC's PRE on, 2 of 3 vectorise: momentum -32 %, record a005-rhs-simd-lab-12900k-2). solver_golden catches a compiler that
# changes the answer.
if(CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
  set_source_files_properties(src/case/channel_rhs.cpp PROPERTIES COMPILE_OPTIONS -fno-tree-pre)
endif()
# A-034: WALE by rows (Channel::updateNutRows). With errno semantics std::sqrt keeps a library call for negative arguments and the
# `omp simd` loop stays scalar; -fno-math-errno (GCC, Clang and the LLVM-based Intel compilers) makes it one vector square root. It
# changes no result (sqrt is correctly rounded either way). Scoped to the file, like -fno-tree-pre above. Other compilers keep the
# portable loop as it is.
if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang|IntelLLVM")
  set_source_files_properties(src/case/channel_sgs.cpp PROPERTIES COMPILE_OPTIONS -fno-math-errno)
endif()
target_include_directories(chan_solver PUBLIC src ${FFTW3_INCLUDE_DIR})
target_link_libraries(chan_solver PUBLIC MPI::MPI_CXX ${FFTW3_LIBRARY})
target_compile_options(chan_solver PRIVATE ${CH395_FLAGS} ${CH395_OMP_SIMD} -Wshadow)
add_executable(channel395 src/case/main.cpp)
target_link_libraries(channel395 PRIVATE chan_solver ch395_core)   # ch395_core: Env, config, timers, run.json
target_compile_options(channel395 PRIVATE ${CH395_FLAGS} -Wshadow)
# the 60k-cell grid of the case (blockMesh's formula, full precision): <build>/case/grid.dat
add_custom_command(OUTPUT ${CMAKE_CURRENT_BINARY_DIR}/case/grid.dat
  COMMAND ${CMAKE_COMMAND} -E make_directory ${CMAKE_CURRENT_BINARY_DIR}/case
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tools/make_grid.py -o ${CMAKE_CURRENT_BINARY_DIR}/case/grid.dat
  DEPENDS tools/make_grid.py)
add_custom_target(case_grid ALL DEPENDS ${CMAKE_CURRENT_BINARY_DIR}/case/grid.dat)
foreach(m m1 m2 m3 m4 mg)   # test_mg: multigrid vs FFT pressure solver (A-012), run as part of solver_m2
  add_executable(test_${m} tests/test_${m}.cpp)
  target_link_libraries(test_${m} PRIVATE chan_solver)
  target_compile_options(test_${m} PRIVATE ${CH395_FLAGS} -Wshadow)
endforeach()

# --- tests
enable_testing()
function(ch395_test name nprocs)
  add_executable(${name} tests/${name}.cpp)
  target_link_libraries(${name} PRIVATE ch395_core)
  target_compile_options(${name} PRIVATE ${CH395_FLAGS})
  separate_arguments(_pre UNIX_COMMAND "${MPIEXEC_PREFLAGS} ${CH395_MPIEXEC_PREFLAGS}")
  add_test(NAME ${name}_np${nprocs}
           COMMAND ${MPIEXEC_EXECUTABLE} ${MPIEXEC_NUMPROC_FLAG} ${nprocs} ${_pre}
                   $<TARGET_FILE:${name}> ${MPIEXEC_POSTFLAGS})
  set_tests_properties(${name}_np${nprocs} PROPERTIES TIMEOUT 60 ENVIRONMENT "OMP_NUM_THREADS=1")
endfunction()

ch395_test(test_config 1)
ch395_test(test_core_mpi 2)
add_executable(test_procgrid tests/test_procgrid.cpp)   # process-grid chooser (A-003); serial
target_link_libraries(test_procgrid PRIVATE chan_solver)
target_compile_options(test_procgrid PRIVATE ${CH395_FLAGS} -Wshadow)
add_test(NAME test_procgrid COMMAND $<TARGET_FILE:test_procgrid>)
set_tests_properties(test_procgrid PROPERTIES TIMEOUT 30)
# A-061 (A3): the pressure solvers' destructors free no communicator while an exception unwinds, nor after MPI_Finalize; 2 ranks
add_executable(test_teardown tests/test_teardown.cpp)
target_link_libraries(test_teardown PRIVATE chan_solver)
target_compile_options(test_teardown PRIVATE ${CH395_FLAGS} -Wshadow)
separate_arguments(_td_pre UNIX_COMMAND "${MPIEXEC_PREFLAGS} ${CH395_MPIEXEC_PREFLAGS}")
add_test(NAME test_teardown_np2 COMMAND ${MPIEXEC_EXECUTABLE} ${MPIEXEC_NUMPROC_FLAG} 2 ${_td_pre} $<TARGET_FILE:test_teardown>
         ${MPIEXEC_POSTFLAGS})
set_tests_properties(test_teardown_np2 PROPERTIES TIMEOUT 60 ENVIRONMENT "OMP_NUM_THREADS=1")

# A-066 (F1): the scripted tests run up to 8 ranks on any machine. Open MPI refuses more ranks than cores unless told to oversubscribe;
# MPICH's mpiexec (Hydra) oversubscribes by default and does not know Open MPI's options. Detected from `mpiexec --version`; set
# CH395_MPI_OVERSUBSCRIBE to override (the scripts' MPIRUN_FLAGS; tests/mpiflags.sh does the same when they are run by hand).
if(NOT DEFINED CH395_MPI_OVERSUBSCRIBE)
  execute_process(COMMAND ${MPIEXEC_EXECUTABLE} --version OUTPUT_VARIABLE _mpi_ver ERROR_VARIABLE _mpi_ver TIMEOUT 60)
  if(_mpi_ver MATCHES "[Oo]pen MPI|OpenRTE")
    set(_mpi_os "--map-by :OVERSUBSCRIBE")
  else()
    set(_mpi_os "")
  endif()
  set(CH395_MPI_OVERSUBSCRIBE "${_mpi_os}" CACHE STRING "Launcher option for more test ranks than cores (Open MPI: --map-by :OVERSUBSCRIBE; MPICH: none)")
endif()
message(STATUS "channel395 tests: MPIRUN_FLAGS '${CH395_MPI_OVERSUBSCRIBE}' (launcher ${MPIEXEC_EXECUTABLE})")

# Milestone tests of the solver: 40 runs on 1-8 ranks and several process grids (tests/run_tests.sh).
string(REPLACE ";" " " _mpi_pre "${MPIEXEC_PREFLAGS} ${CH395_MPIEXEC_PREFLAGS}")
foreach(m m1 m2 m3 m4)
  add_test(NAME solver_${m} COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/tests/run_tests.sh ${m}
           WORKING_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR})
  set_tests_properties(solver_${m} PROPERTIES TIMEOUT 900 ENVIRONMENT
    "BIN=${CMAKE_CURRENT_BINARY_DIR};GRID=${CMAKE_CURRENT_BINARY_DIR}/case/grid.dat;OUT_DIR=${CMAKE_CURRENT_BINARY_DIR}/test-out;MPIRUN=${MPIEXEC_EXECUTABLE};MPIRUN_FLAGS=${CH395_MPI_OVERSUBSCRIBE} ${_mpi_pre};OMP_NUM_THREADS=1")
endforeach()

# Bitwise restart (A-001, A-007): 20 steps == 10 + restart + 10 on 1 and 4 ranks, fixed and adaptive dt (tests/restart_test.sh).
add_test(NAME solver_restart COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/tests/restart_test.sh
         WORKING_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR})
set_tests_properties(solver_restart PROPERTIES TIMEOUT 900 ENVIRONMENT
  "BIN=${CMAKE_CURRENT_BINARY_DIR};GRID=${CMAKE_CURRENT_BINARY_DIR}/case/grid.dat;OUT_DIR=${CMAKE_CURRENT_BINARY_DIR}/test-out;MPIRUN=${MPIEXEC_EXECUTABLE};MPIRUN_FLAGS=${CH395_MPI_OVERSUBSCRIBE} ${_mpi_pre};OMP_NUM_THREADS=1")

# Robustness (A-056): bad config and an uncreatable output directory stop every rank with a message; restart.txt's header is written
# and checked (mesh, checksum; cross-layout read; legacy one-line file) (tests/robustness_test.sh).
add_test(NAME solver_robustness COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/tests/robustness_test.sh
         WORKING_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR})
set_tests_properties(solver_robustness PROPERTIES TIMEOUT 900 ENVIRONMENT
  "BIN=${CMAKE_CURRENT_BINARY_DIR};GRID=${CMAKE_CURRENT_BINARY_DIR}/case/grid.dat;OUT_DIR=${CMAKE_CURRENT_BINARY_DIR}/test-out;MPIRUN=${MPIEXEC_EXECUTABLE};MPIRUN_FLAGS=${CH395_MPI_OVERSUBSCRIBE} ${_mpi_pre};OMP_NUM_THREADS=1")

# Golden short-run regression (O-003): 60 steps on 1 and 4 ranks vs tests/golden/profile-40x50x30.csv (tests/golden_test.py).
add_test(NAME solver_golden COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/golden_test.py
         WORKING_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR})
set_tests_properties(solver_golden PROPERTIES TIMEOUT 300 ENVIRONMENT
  "BIN=${CMAKE_CURRENT_BINARY_DIR};GRID=${CMAKE_CURRENT_BINARY_DIR}/case/grid.dat;OUT_DIR=${CMAKE_CURRENT_BINARY_DIR}/test-out;MPIRUN=${MPIEXEC_EXECUTABLE};MPIRUN_FLAGS=${CH395_MPI_OVERSUBSCRIBE} ${_mpi_pre};OMP_NUM_THREADS=1")

# FFTW planning options (A-002): measure + wisdom round trip, bitwise with wisdom, unknown plan rejected (tests/fftw_plan_test.sh).
add_test(NAME solver_fftw_plan COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/tests/fftw_plan_test.sh
         WORKING_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR})
set_tests_properties(solver_fftw_plan PROPERTIES TIMEOUT 900 ENVIRONMENT
  "BIN=${CMAKE_CURRENT_BINARY_DIR};GRID=${CMAKE_CURRENT_BINARY_DIR}/case/grid.dat;OUT_DIR=${CMAKE_CURRENT_BINARY_DIR}/test-out;MPIRUN=${MPIEXEC_EXECUTABLE};MPIRUN_FLAGS=${CH395_MPI_OVERSUBSCRIBE} ${_mpi_pre};OMP_NUM_THREADS=1")

# Output contracts (O-006): run.json for bench/run_scaling.py, profile CSV + half windows for compare.py (tests/outputs_test.py).
add_test(NAME solver_outputs COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/outputs_test.py
         WORKING_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR})
set_tests_properties(solver_outputs PROPERTIES TIMEOUT 900 ENVIRONMENT
  "BIN=${CMAKE_CURRENT_BINARY_DIR};GRID=${CMAKE_CURRENT_BINARY_DIR}/case/grid.dat;OUT_DIR=${CMAKE_CURRENT_BINARY_DIR}/test-out;MPIRUN=${MPIEXEC_EXECUTABLE};MPIRUN_FLAGS=${CH395_MPI_OVERSUBSCRIBE} ${_mpi_pre};OMP_NUM_THREADS=1")

# Communication plan (A-003 follow-up): the solver's measured per-step traffic, the projection's plan (bench/eval/spec.json,
# bench/model/geometry.py) and the run.dims=auto chooser's GridModel agree exactly (tests/comm_plan_test.py).
add_test(NAME solver_comm_plan COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/comm_plan_test.py
         WORKING_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR})
set_tests_properties(solver_comm_plan PROPERTIES TIMEOUT 600 ENVIRONMENT
  "BIN=${CMAKE_CURRENT_BINARY_DIR};OUT_DIR=${CMAKE_CURRENT_BINARY_DIR}/test-out;MPIRUN=${MPIEXEC_EXECUTABLE};MPIRUN_FLAGS=${CH395_MPI_OVERSUBSCRIBE} ${_mpi_pre};OMP_NUM_THREADS=1")

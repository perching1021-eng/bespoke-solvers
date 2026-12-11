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
find_package(OpenMP REQUIRED COMPONENTS CXX)

set(CH395_FLAGS -Wall -Wextra -Wpedantic)
if(CH395_WARNINGS_AS_ERRORS)
  list(APPEND CH395_FLAGS -Werror)
endif()
if(CH395_NATIVE AND CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
  list(APPEND CH395_FLAGS -march=native)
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
target_link_libraries(ch395_core PUBLIC MPI::MPI_CXX OpenMP::OpenMP_CXX)
target_compile_options(ch395_core PRIVATE ${CH395_FLAGS})

add_executable(ch395 src/main.cpp)
target_link_libraries(ch395 PRIVATE ch395_core)
target_compile_options(ch395 PRIVATE ${CH395_FLAGS})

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

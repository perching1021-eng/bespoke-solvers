cmake_minimum_required(VERSION 3.20)
project(cf2d LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release CACHE STRING "" FORCE)
endif()
option(CF2D_NATIVE "Compile with -march=native" ON)
set(CF2D_LANES "" CACHE STRING "Cells per SIMD batch; empty = the machine's vector width in doubles")

add_compile_options(-Wall -Wextra -Wpedantic -Wno-unknown-pragmas)
if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang|IntelLLVM")
  add_compile_options(-fopenmp-simd -fno-math-errno -fno-trapping-math)   # needed to vectorise the ?: selects; values unchanged
  if(CF2D_NATIVE)
    add_compile_options(-march=native)
  endif()
endif()

add_library(cf2d_chemistry src/chemistry/mechanism.cpp src/chemistry/integrator.cpp)
target_include_directories(cf2d_chemistry PUBLIC src)
if(CF2D_LANES)
  target_compile_definitions(cf2d_chemistry PRIVATE CF2D_LANES=${CF2D_LANES})
endif()

add_executable(chem_check tools/chem_check.cpp)
target_link_libraries(chem_check PRIVATE cf2d_chemistry)

enable_testing()
add_executable(test_chemistry tests/test_chemistry.cpp)
target_link_libraries(test_chemistry PRIVATE cf2d_chemistry)
add_test(NAME chemistry COMMAND test_chemistry ${CMAKE_CURRENT_SOURCE_DIR}/tests/data)

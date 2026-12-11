// Parallel field I/O with MPI-IO: every rank writes its own box straight into
// one shared file, so no rank ever holds the whole field (needed at 100k ranks).
//
// File format: raw doubles in the machine's byte order (little-endian on x86),
// global cell order with x fastest, then y, then z; no header (the sizes come
// from the grid). Several fields are stored one after another: a vector field
// is three blocks Ux, Uy, Uz. In Python:
//     numpy.fromfile(path).reshape(nfields, nz, ny, nx)
// The file is identical whatever the number of ranks: tests/test_m1 checks this.
#pragma once
#include <initializer_list>
#include <string>
#include "decomp.hpp"
#include "field.hpp"

namespace core {

void writeFields(const std::string& path, std::initializer_list<const Field*> fields,
                 const Decomp& d);
void readFields(const std::string& path, std::initializer_list<Field*> fields,
                const Decomp& d);

}  // namespace core

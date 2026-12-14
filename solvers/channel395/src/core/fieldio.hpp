// Parallel field I/O with MPI-IO: every rank writes its own box straight into
// one shared file, so no rank ever holds the whole field (needed at 100k ranks).
//
// File format: raw doubles in the machine's byte order (little-endian on x86),
// global cell order with x fastest, then y, then z; no header (the sizes come
// from the grid). Several fields are stored one after another: a vector field
// is three blocks Ux, Uy, Uz. In Python:
//     numpy.fromfile(path).reshape(nfields, nz, ny, nx)
// The file is identical whatever the number of ranks: tests/test_m1 checks this.
//
// A-056: writeFields writes PATH.tmp and renames it to PATH (rank 0) once every rank has written, so a run killed during a write
// leaves the previous file whole. With durable, the data is also flushed to storage (MPI_File_sync) before the rename. The bytes of
// the file are unchanged (still no header: the restart header lives in restart.txt, case/main.cpp).
#pragma once
#include <cstdint>
#include <initializer_list>
#include <string>
#include "decomp.hpp"
#include "field.hpp"

namespace core {

void writeFields(const std::string& path, std::initializer_list<const Field*> fields,
                 const Decomp& d, bool durable = false);
// A-061 (A4): the write itself, to FILE exactly (no rename), for a caller that renames several files as a set (the restart pair,
// case/main.cpp). Every MPI-IO call is checked, the size after the close must be the fields' size (rank 0, broadcast), and with
// durable the data is flushed to storage before the (checked) close. Any failure aborts every rank. Collective on d.comm.
void writeFieldsFile(const std::string& file, std::initializer_list<const Field*> fields, const Decomp& d, bool durable);
// A-056: a checksum of the fields' interiors as a field file stores them, the same on any decomposition: the wrapping sum over cells
// of a 64-bit mix of (field number, global cell index, the value's bits), summed over d.comm (integer sums are exact and
// order-free). Collective on d.comm.
std::uint64_t fieldsChecksum(std::initializer_list<const Field*> fields, const Decomp& d);
void readFields(const std::string& path, std::initializer_list<Field*> fields,
                const Decomp& d);

}  // namespace core

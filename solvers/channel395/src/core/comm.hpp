// Communication: halo exchange and global reductions, with counters.
//
// Every message and every reduction the solver does goes through these
// functions, so the counters below are a complete record of its communication.
// That record is the first thing to compare against OpenFOAM (bench/mpicount):
// at 100k cores the number of global reductions per step, not the flops, is
// what limits strong scaling (notes/05).
#pragma once
#include <initializer_list>
#include "decomp.hpp"
#include "field.hpp"

namespace core {

struct CommStats {
    long haloCalls = 0;    // calls to exchange()
    long haloMsgs = 0;     // point-to-point messages sent by this rank
    long haloBytes = 0;    // bytes sent by this rank
    long allreduces = 0;   // global reductions (each is one MPI_Allreduce)
    long alltoalls = 0;    // transposes (each is one MPI_Alltoallv in a sub-communicator)
    long alltoallBytes = 0;  // bytes this rank sent in them (excluding to itself)
};
extern CommStats stats;

// Fill the ghost layers of all listed fields (same box size) from the face
// neighbours. All fields travel in one message per neighbour. Ghosts on
// physical boundaries (walls) are not touched.
void exchange(std::initializer_list<Field*> fields, const Decomp& d);
inline void exchange(VecField& U, const Decomp& d) { exchange({&U[0], &U[1], &U[2]}, d); }

// Like exchange(), but also fills edge and corner ghosts (e.g. (i-1, j+1)),
// which the staggered convection and stress terms need. Three rounds of
// messages (x, then y, then z) instead of one. Wall ghosts are still left to
// the caller's boundary conditions.
void exchangeAll(std::initializer_list<Field*> fields, const Decomp& d);
inline void exchangeAll(VecField& U, const Decomp& d) { exchangeAll({&U[0], &U[1], &U[2]}, d); }

// Global reductions over all ranks (one MPI_Allreduce each).
double gSum(double x, const Decomp& d);
double gMax(double x, const Decomp& d);
// Several sums in ONE reduction: x[0..m-1] are replaced by their global sums.
void gSumN(double* x, int m, const Decomp& d);
// Several maxima in ONE reduction (A-063: the CFL's convective and diffusive numbers).
void gMaxN(double* x, int m, const Decomp& d);

}  // namespace core

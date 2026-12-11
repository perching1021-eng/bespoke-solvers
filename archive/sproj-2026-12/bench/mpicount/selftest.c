/* Known MPI call pattern for selftest.sh. Per rank, with 2 ranks:
 * Allreduce 3 (24 bytes), Bcast 1 (16 bytes on rank 0 only), Isend 2, Irecv 2,
 * Waitall 1, Waitany 2, Sendrecv 1, Barrier 1. */
#include <mpi.h>
int main(int argc, char **argv)
{
    MPI_Init(&argc, &argv);
    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    int other = (rank + 1) % size;
    double x = rank, y;
    for (int i = 0; i < 3; i++) MPI_Allreduce(&x, &y, 1, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
    int v[4] = {1, 2, 3, 4};
    MPI_Bcast(v, 4, MPI_INT, 0, MPI_COMM_WORLD);
    double s[2] = {x, x}, r[2];
    MPI_Request q[2];
    MPI_Irecv(&r[0], 1, MPI_DOUBLE, other, 1, MPI_COMM_WORLD, &q[0]);
    MPI_Isend(&s[0], 1, MPI_DOUBLE, other, 1, MPI_COMM_WORLD, &q[1]);
    MPI_Waitall(2, q, MPI_STATUSES_IGNORE);
    MPI_Irecv(&r[1], 1, MPI_DOUBLE, other, 2, MPI_COMM_WORLD, &q[0]);
    MPI_Isend(&s[1], 1, MPI_DOUBLE, other, 2, MPI_COMM_WORLD, &q[1]);
    int idx;
    MPI_Waitany(2, q, &idx, MPI_STATUS_IGNORE);
    MPI_Waitany(2, q, &idx, MPI_STATUS_IGNORE);
    MPI_Sendrecv(&x, 1, MPI_DOUBLE, other, 3, &y, 1, MPI_DOUBLE, other, 3, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
    MPI_Barrier(MPI_COMM_WORLD);
    MPI_Finalize();
    return 0;
}

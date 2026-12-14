/* Known communication pattern for testing mpicount (run on 2 ranks). */
#include <mpi.h>
#include <stdlib.h>
int main(int argc, char **argv) {
    MPI_Init(&argc, &argv);
    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    int iters = argc > 1 ? atoi(argv[1]) : 10;
    double buf[100] = {0}, rbuf[100];
    int peer = (rank + 1) % size;
    int from = (rank - 1 + size) % size;
    for (int i = 0; i < iters; ++i) { /* "halo": 1 Isend + 1 Irecv of 100 doubles per iteration */
        MPI_Request q[2];
        MPI_Irecv(rbuf, 100, MPI_DOUBLE, from, 0, MPI_COMM_WORLD, &q[0]);
        MPI_Isend(buf, 100, MPI_DOUBLE, peer, 0, MPI_COMM_WORLD, &q[1]);
        MPI_Waitall(2, q, MPI_STATUSES_IGNORE);
        double x = 1.0, y;                       /* "reduction": 1 Allreduce of 1 double */
        MPI_Allreduce(&x, &y, 1, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
    }
    int *a = calloc((size_t)size * 4, sizeof(int)), *b = calloc((size_t)size * 4, sizeof(int));
    MPI_Alltoall(a, 4, MPI_INT, b, 4, MPI_INT, MPI_COMM_WORLD);  /* 4 ints to each peer */
    MPI_Barrier(MPI_COMM_WORLD);
    { /* O-008: NBX-style pieces (Issend, Probe, Ibarrier + Waitany) and a Scan, once each */
        int out = rank, in = -1, idx = -1;
        MPI_Request q;
        MPI_Status st;
        MPI_Issend(&out, 1, MPI_INT, peer, 1, MPI_COMM_WORLD, &q);
        MPI_Probe(from, 1, MPI_COMM_WORLD, &st);
        MPI_Recv(&in, 1, MPI_INT, from, 1, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
        MPI_Wait(&q, MPI_STATUS_IGNORE);
        MPI_Ibarrier(MPI_COMM_WORLD, &q);
        MPI_Waitany(1, &q, &idx, MPI_STATUS_IGNORE);
        double x = 1.0, y;
        MPI_Scan(&x, &y, 1, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
    }
    { /* A-056: a self-send pair (a local copy, not a message), a send to MPI_PROC_NULL (a no-op), and in-place collectives */
        double s = 1.0, r = 0.0;
        MPI_Request q[2];
        MPI_Irecv(&r, 1, MPI_DOUBLE, rank, 2, MPI_COMM_WORLD, &q[0]);
        MPI_Isend(&s, 1, MPI_DOUBLE, rank, 2, MPI_COMM_WORLD, &q[1]);
        MPI_Waitall(2, q, MPI_STATUSES_IGNORE);
        MPI_Send(&s, 1, MPI_DOUBLE, MPI_PROC_NULL, 3, MPI_COMM_WORLD);
        int g[2 * 64] = {0}, mine[3] = {1, 2, 3}, all[3 * 64] = {0};
        MPI_Allgather(MPI_IN_PLACE, 0, MPI_DATATYPE_NULL, g, 2, MPI_INT, MPI_COMM_WORLD);   /* 2 ints of own block */
        MPI_Gather(rank == 0 ? MPI_IN_PLACE : mine, 3, MPI_INT, all, 3, MPI_INT, 0, MPI_COMM_WORLD);   /* root: 0 bytes */
        MPI_Scatter(all, 3, MPI_INT, rank == 0 ? MPI_IN_PLACE : mine, 3, MPI_INT, 0, MPI_COMM_WORLD);  /* root: 0 bytes */
    }
    if (size == 2) { /* A-065: a send-only Sendrecv (rank 0: source MPI_PROC_NULL) meets a receive-only one (rank 1: dest MPI_PROC_NULL) */
        double s5[5] = {0}, r5[5];
        if (rank == 0)
            MPI_Sendrecv(s5, 5, MPI_DOUBLE, 1, 4, r5, 5, MPI_DOUBLE, MPI_PROC_NULL, 4, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
        else
            MPI_Sendrecv(s5, 5, MPI_DOUBLE, MPI_PROC_NULL, 4, r5, 5, MPI_DOUBLE, 0, 4, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
    }
    free(a);
    free(b);
    MPI_Finalize();
    return 0;
}

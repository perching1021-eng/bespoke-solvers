/*
 * mpicount: a tiny PMPI interposer that counts MPI calls, bytes and blocking time
 * per rank. No OpenFOAM changes needed: it is loaded with LD_PRELOAD.
 *
 * Why: the scaling wall at ~10k cores is set by HOW MANY synchronising calls a
 * time step makes (global reductions, halo exchanges) times their latency. Those
 * counts can be measured exactly on a laptop.
 *
 * Build:  bash build.sh    (needs mpicc from the same MPI that OpenFOAM uses)
 * Check:  bash selftest.sh (known call counts from a small MPI program)
 *         bash coverage.sh (which MPI calls OpenFOAM's libPstream uses that are NOT wrapped)
 * Run:    mpirun -np 4 -x LD_PRELOAD=$PWD/libmpicount.so -x MPICOUNT_DIR=/some/dir \
 *                 pimpleFoam -parallel
 * Output: one file per rank, $MPICOUNT_DIR/mpicount.<rank>.tsv, written at MPI_Finalize.
 *         Columns: call, count, bytes, seconds (time spent inside the call).
 *         bytes = payload in this rank's send-side arguments (count x type size; for the
 *         v-variants the sum of send counts; Bcast/Scatter/Scatterv: root only).
 *         For non-blocking calls (I*) seconds is only the time to post; the waiting
 *         shows up in the Wait and Test calls.
 * Per-step numbers: run two lengths (e.g. 20 and 60 steps) and subtract with
 *         mpicount_diff.py -- that cancels setup/IO traffic exactly.
 *
 * A call that is not wrapped here is invisible. Run coverage.sh once OpenFOAM is
 * installed and add a wrapper for any communication call it reports.
 * Every wrapper calls the PMPI_ version, so behaviour is unchanged.
 */
#include <mpi.h>
#include <stdio.h>
#include <stdlib.h>

/* One list of names drives both the enum and the output labels, so they cannot drift apart. */
#define CALLS(X)                                                                     \
    X(Allreduce) X(Iallreduce) X(Reduce) X(Ireduce) X(Bcast) X(Ibcast)               \
    X(Allgather) X(Allgatherv) X(Gather) X(Gatherv) X(Scatter) X(Scatterv)           \
    X(Alltoall) X(Alltoallv) X(Barrier) X(Ibarrier)                                  \
    X(Send) X(Bsend) X(Ssend) X(Rsend) X(Recv) X(Sendrecv) X(Isend) X(Issend) X(Irecv) \
    X(Wait) X(Waitall) X(Waitany) X(Waitsome) X(Test) X(Testall) X(Testany) X(Testsome) \
    X(Probe) X(Iprobe)

enum {
#define X(name) C_##name,
    CALLS(X)
#undef X
    C_N
};
static const char *names[C_N] = {
#define X(name) #name,
    CALLS(X)
#undef X
};
static long long cnt[C_N];
static long long byt[C_N];
static double sec[C_N];

static long long tsize(MPI_Datatype t)
{
    int s = 0;
    if (t == MPI_DATATYPE_NULL) return 0;
    PMPI_Type_size(t, &s);
    return s;
}
static long long nbytes(int count, MPI_Datatype t) { return (long long)count * tsize(t); }
static int is_root(int root, MPI_Comm comm)
{
    int r = -1;
    PMPI_Comm_rank(comm, &r);
    return r == root;
}
static long long vbytes(const int counts[], MPI_Datatype t, MPI_Comm comm)
{
    int n = 0;
    long long s = 0;
    if (!counts) return 0;
    PMPI_Comm_size(comm, &n);
    for (int i = 0; i < n; i++) s += counts[i];
    return s * tsize(t);
}

#define TIMED(name, call)                        \
    do {                                         \
        double t0_ = PMPI_Wtime();               \
        int rc_ = (call);                        \
        sec[C_##name] += PMPI_Wtime() - t0_;     \
        cnt[C_##name]++;                         \
        return rc_;                              \
    } while (0)
#define BYTES(name, n) (byt[C_##name] += (n))

/* ---- collectives ---- */
int MPI_Allreduce(const void *sb, void *rb, int c, MPI_Datatype t, MPI_Op op, MPI_Comm comm)
{ BYTES(Allreduce, nbytes(c, t)); TIMED(Allreduce, PMPI_Allreduce(sb, rb, c, t, op, comm)); }

int MPI_Iallreduce(const void *sb, void *rb, int c, MPI_Datatype t, MPI_Op op, MPI_Comm comm, MPI_Request *r)
{ BYTES(Iallreduce, nbytes(c, t)); TIMED(Iallreduce, PMPI_Iallreduce(sb, rb, c, t, op, comm, r)); }

int MPI_Reduce(const void *sb, void *rb, int c, MPI_Datatype t, MPI_Op op, int root, MPI_Comm comm)
{ BYTES(Reduce, nbytes(c, t)); TIMED(Reduce, PMPI_Reduce(sb, rb, c, t, op, root, comm)); }

int MPI_Ireduce(const void *sb, void *rb, int c, MPI_Datatype t, MPI_Op op, int root, MPI_Comm comm, MPI_Request *r)
{ BYTES(Ireduce, nbytes(c, t)); TIMED(Ireduce, PMPI_Ireduce(sb, rb, c, t, op, root, comm, r)); }

int MPI_Bcast(void *b, int c, MPI_Datatype t, int root, MPI_Comm comm)
{ if (is_root(root, comm)) BYTES(Bcast, nbytes(c, t)); TIMED(Bcast, PMPI_Bcast(b, c, t, root, comm)); }

int MPI_Ibcast(void *b, int c, MPI_Datatype t, int root, MPI_Comm comm, MPI_Request *r)
{ if (is_root(root, comm)) BYTES(Ibcast, nbytes(c, t)); TIMED(Ibcast, PMPI_Ibcast(b, c, t, root, comm, r)); }

int MPI_Allgather(const void *sb, int sc, MPI_Datatype st, void *rb, int rc, MPI_Datatype rt, MPI_Comm comm)
{ BYTES(Allgather, nbytes(sc, st)); TIMED(Allgather, PMPI_Allgather(sb, sc, st, rb, rc, rt, comm)); }

int MPI_Allgatherv(const void *sb, int sc, MPI_Datatype st, void *rb, const int rcs[], const int dis[],
                   MPI_Datatype rt, MPI_Comm comm)
{ BYTES(Allgatherv, nbytes(sc, st)); TIMED(Allgatherv, PMPI_Allgatherv(sb, sc, st, rb, rcs, dis, rt, comm)); }

int MPI_Gather(const void *sb, int sc, MPI_Datatype st, void *rb, int rc, MPI_Datatype rt, int root, MPI_Comm comm)
{ BYTES(Gather, nbytes(sc, st)); TIMED(Gather, PMPI_Gather(sb, sc, st, rb, rc, rt, root, comm)); }

int MPI_Gatherv(const void *sb, int sc, MPI_Datatype st, void *rb, const int rcs[], const int dis[],
                MPI_Datatype rt, int root, MPI_Comm comm)
{ BYTES(Gatherv, nbytes(sc, st)); TIMED(Gatherv, PMPI_Gatherv(sb, sc, st, rb, rcs, dis, rt, root, comm)); }

int MPI_Scatter(const void *sb, int sc, MPI_Datatype st, void *rb, int rc, MPI_Datatype rt, int root, MPI_Comm comm)
{
    if (is_root(root, comm)) { int n = 0; PMPI_Comm_size(comm, &n); BYTES(Scatter, n * nbytes(sc, st)); }
    TIMED(Scatter, PMPI_Scatter(sb, sc, st, rb, rc, rt, root, comm));
}

int MPI_Scatterv(const void *sb, const int scs[], const int dis[], MPI_Datatype st, void *rb, int rc,
                 MPI_Datatype rt, int root, MPI_Comm comm)
{ if (is_root(root, comm)) BYTES(Scatterv, vbytes(scs, st, comm)); TIMED(Scatterv, PMPI_Scatterv(sb, scs, dis, st, rb, rc, rt, root, comm)); }

int MPI_Alltoall(const void *sb, int sc, MPI_Datatype st, void *rb, int rc, MPI_Datatype rt, MPI_Comm comm)
{ int n = 0; PMPI_Comm_size(comm, &n); BYTES(Alltoall, n * nbytes(sc, st)); TIMED(Alltoall, PMPI_Alltoall(sb, sc, st, rb, rc, rt, comm)); }

int MPI_Alltoallv(const void *sb, const int scs[], const int sdis[], MPI_Datatype st, void *rb,
                  const int rcs[], const int rdis[], MPI_Datatype rt, MPI_Comm comm)
{ BYTES(Alltoallv, vbytes(scs, st, comm)); TIMED(Alltoallv, PMPI_Alltoallv(sb, scs, sdis, st, rb, rcs, rdis, rt, comm)); }

int MPI_Barrier(MPI_Comm comm)
{ TIMED(Barrier, PMPI_Barrier(comm)); }

int MPI_Ibarrier(MPI_Comm comm, MPI_Request *r)
{ TIMED(Ibarrier, PMPI_Ibarrier(comm, r)); }

/* ---- point to point ---- */
int MPI_Send(const void *b, int c, MPI_Datatype t, int dst, int tag, MPI_Comm comm)
{ BYTES(Send, nbytes(c, t)); TIMED(Send, PMPI_Send(b, c, t, dst, tag, comm)); }

int MPI_Bsend(const void *b, int c, MPI_Datatype t, int dst, int tag, MPI_Comm comm)
{ BYTES(Bsend, nbytes(c, t)); TIMED(Bsend, PMPI_Bsend(b, c, t, dst, tag, comm)); }

int MPI_Ssend(const void *b, int c, MPI_Datatype t, int dst, int tag, MPI_Comm comm)
{ BYTES(Ssend, nbytes(c, t)); TIMED(Ssend, PMPI_Ssend(b, c, t, dst, tag, comm)); }

int MPI_Rsend(const void *b, int c, MPI_Datatype t, int dst, int tag, MPI_Comm comm)
{ BYTES(Rsend, nbytes(c, t)); TIMED(Rsend, PMPI_Rsend(b, c, t, dst, tag, comm)); }

int MPI_Recv(void *b, int c, MPI_Datatype t, int src, int tag, MPI_Comm comm, MPI_Status *s)
{ TIMED(Recv, PMPI_Recv(b, c, t, src, tag, comm, s)); }

int MPI_Sendrecv(const void *sb, int sc, MPI_Datatype st, int dst, int stag, void *rb, int rc,
                 MPI_Datatype rt, int src, int rtag, MPI_Comm comm, MPI_Status *s)
{ BYTES(Sendrecv, nbytes(sc, st)); TIMED(Sendrecv, PMPI_Sendrecv(sb, sc, st, dst, stag, rb, rc, rt, src, rtag, comm, s)); }

int MPI_Isend(const void *b, int c, MPI_Datatype t, int dst, int tag, MPI_Comm comm, MPI_Request *r)
{ BYTES(Isend, nbytes(c, t)); TIMED(Isend, PMPI_Isend(b, c, t, dst, tag, comm, r)); }

int MPI_Issend(const void *b, int c, MPI_Datatype t, int dst, int tag, MPI_Comm comm, MPI_Request *r)
{ BYTES(Issend, nbytes(c, t)); TIMED(Issend, PMPI_Issend(b, c, t, dst, tag, comm, r)); }

int MPI_Irecv(void *b, int c, MPI_Datatype t, int src, int tag, MPI_Comm comm, MPI_Request *r)
{ TIMED(Irecv, PMPI_Irecv(b, c, t, src, tag, comm, r)); }

/* ---- completion ---- */
int MPI_Wait(MPI_Request *r, MPI_Status *s)
{ TIMED(Wait, PMPI_Wait(r, s)); }

int MPI_Waitall(int n, MPI_Request r[], MPI_Status s[])
{ TIMED(Waitall, PMPI_Waitall(n, r, s)); }

int MPI_Waitany(int n, MPI_Request r[], int *idx, MPI_Status *s)
{ TIMED(Waitany, PMPI_Waitany(n, r, idx, s)); }

int MPI_Waitsome(int n, MPI_Request r[], int *outn, int idx[], MPI_Status s[])
{ TIMED(Waitsome, PMPI_Waitsome(n, r, outn, idx, s)); }

int MPI_Test(MPI_Request *r, int *flag, MPI_Status *s)
{ TIMED(Test, PMPI_Test(r, flag, s)); }

int MPI_Testall(int n, MPI_Request r[], int *flag, MPI_Status s[])
{ TIMED(Testall, PMPI_Testall(n, r, flag, s)); }

int MPI_Testany(int n, MPI_Request r[], int *idx, int *flag, MPI_Status *s)
{ TIMED(Testany, PMPI_Testany(n, r, idx, flag, s)); }

int MPI_Testsome(int n, MPI_Request r[], int *outn, int idx[], MPI_Status s[])
{ TIMED(Testsome, PMPI_Testsome(n, r, outn, idx, s)); }

int MPI_Probe(int src, int tag, MPI_Comm comm, MPI_Status *s)
{ TIMED(Probe, PMPI_Probe(src, tag, comm, s)); }

int MPI_Iprobe(int src, int tag, MPI_Comm comm, int *flag, MPI_Status *s)
{ TIMED(Iprobe, PMPI_Iprobe(src, tag, comm, flag, s)); }

/* ---- output ---- */
int MPI_Finalize(void)
{
    int rank = 0;
    PMPI_Comm_rank(MPI_COMM_WORLD, &rank);
    const char *dir = getenv("MPICOUNT_DIR");
    char path[4096];
    snprintf(path, sizeof path, "%s/mpicount.%d.tsv", dir && *dir ? dir : ".", rank);
    FILE *f = fopen(path, "w");
    if (f) {
        fprintf(f, "call\tcount\tbytes\tseconds\n");
        for (int i = 0; i < C_N; i++)
            fprintf(f, "%s\t%lld\t%lld\t%.6f\n", names[i], cnt[i], byt[i], sec[i]);
        fclose(f);
    } else {
        fprintf(stderr, "mpicount: cannot write %s\n", path);
    }
    return PMPI_Finalize();
}

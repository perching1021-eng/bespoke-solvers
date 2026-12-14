/* mpicount: PMPI interposition library -- per-function MPI call counts, bytes and time, plus
 * optional injected latency to emulate a slower network. Works on any dynamically linked MPI
 * program (OpenFOAM included) without recompiling:
 *
 *   LD_PRELOAD=bench/mpicount/libmpicount.so MPICOUNT_DIR=out mpirun -np 4 ./app
 *
 * Env:  MPICOUNT_DIR                 where rank 0 writes mpicount.json (default ".")
 *       MPICOUNT_DELAY_US            injected latency alpha (microseconds), default 0
 *       MPICOUNT_DELAY_NS_PER_BYTE   injected inverse bandwidth beta (ns per byte), default 0
 * Injection model (approximate, see README): sends and Sendrecv pay alpha + beta*bytes before the
 * call; latency-bound collectives pay alpha*ceil(log2 P); all-to-all pays alpha*(P-1) + beta*bytes.
 * A-056: a point-to-point call to this rank (a local copy, e.g. a periodic direction with one rank) is counted as Self_send /
 * Self_recv, and one to MPI_PROC_NULL (a no-op) as Null_p2p, not as the call itself, and neither pays the injected delay. A
 * collective with MPI_IN_PLACE counts this rank's own block from the arguments the standard says are used: Allgather(v) and
 * Alltoall(v) from the receive side; at the root of a Gather(v) / Scatter(v) the in-place block does not move (0 bytes).
 * A-065: MPI_Sendrecv is two operations. The send side is classified by dest (Sendrecv / Self_send / Null_p2p, with the call's time
 * and the injected delay), the receive side by source: Sendrecv_recv (p2p_recv) with the bytes actually received (from the status),
 * Self_recv, or Null_p2p. A receive-only Sendrecv (dest MPI_PROC_NULL, e.g. at a wall) used to count as one no-op and no bytes.
 * Known limits (A-065, external re-audit; by design, not changed):
 *   - Not intercepted: MPI_File_* (MPI-IO), MPI_Comm_split/_split_type/_dup and MPI_Cart_create/_sub. In channel395 they run only at
 *     set-up (Decomp, PoissonFFT, PoissonMG agglomeration) and at a save, never in the time loop, so per-step counts and bytes
 *     (run_scaling.py divides the totals by the steps) do not miss them; a profile of a code that calls them every step would.
 *   - The injected delay is a busy wait before the call, also before nonblocking ones (MPI_Isend, MPI_Iallreduce, ...): an emulated
 *     network cannot overlap its delay with computation, so injected runs are an upper bound for codes that overlap.
 *   - Collectives other than all-to-all pay alpha ceil(log2 P) only, no beta term (their bytes are counted, not delayed).
 */
#include <math.h>
#include <mpi.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum {
    F_SEND, F_ISEND, F_BSEND, F_SSEND, F_SENDRECV, F_RECV, F_IRECV, F_WAIT, F_WAITALL, F_TEST,
    F_ALLREDUCE, F_IALLREDUCE, F_REDUCE, F_BCAST, F_BARRIER, F_ALLGATHER, F_ALLGATHERV, F_GATHER,
    F_GATHERV, F_SCATTER, F_SCATTERV, F_ALLTOALL, F_ALLTOALLV,
    /* O-008: further calls that OpenFOAM's libPstream imports (bench/mpicount/coverage.sh) */
    F_ISSEND, F_PROBE, F_IPROBE, F_WAITANY, F_WAITSOME, F_TESTALL, F_TESTSOME, F_IBARRIER, F_IALLGATHER,
    F_IGATHER, F_IREDUCE, F_ISCATTER, F_SCAN, F_EXSCAN, F_PUT, F_GET, F_ACCUMULATE, F_FETCH_AND_OP,
    F_WIN_LOCK, F_WIN_UNLOCK, F_WIN_LOCK_ALL, F_WIN_UNLOCK_ALL, F_WIN_FLUSH, F_WIN_FLUSH_ALL, F_WIN_FLUSH_LOCAL,
    F_WIN_FLUSH_LOCAL_ALL, F_WIN_SYNC,
    F_SELF_SEND, F_SELF_RECV, F_NULL_P2P,   /* A-056 */
    F_SENDRECV_RECV,                        /* A-065 */
    NF
};
static const char *NAME[NF] = {
    "Send", "Isend", "Bsend", "Ssend", "Sendrecv", "Recv", "Irecv", "Wait", "Waitall", "Test",
    "Allreduce", "Iallreduce", "Reduce", "Bcast", "Barrier", "Allgather", "Allgatherv", "Gather",
    "Gatherv", "Scatter", "Scatterv", "Alltoall", "Alltoallv",
    "Issend", "Probe", "Iprobe", "Waitany", "Waitsome", "Testall", "Testsome", "Ibarrier", "Iallgather",
    "Igather", "Ireduce", "Iscatter", "Scan", "Exscan", "Put", "Get", "Accumulate", "Fetch_and_op",
    "Win_lock", "Win_unlock", "Win_lock_all", "Win_unlock_all", "Win_flush", "Win_flush_all", "Win_flush_local",
    "Win_flush_local_all", "Win_sync", "Self_send", "Self_recv", "Null_p2p", "Sendrecv_recv"};
/* p2p_send: a message on the wire; p2p_recv/wait: completion side; collective: latency-bound
 * tree-like; alltoall: transpose-like; probe: matching without a transfer (e.g. the NBX consensus
 * exchange: Issend + Iprobe + Ibarrier); rma: one-sided transfers; rma_sync: one-sided epoch calls. */
static const char *CAT[NF] = {
    "p2p_send", "p2p_send", "p2p_send", "p2p_send", "p2p_send", "p2p_recv", "p2p_recv", "wait",
    "wait", "wait", "collective", "collective", "collective", "collective", "collective",
    "collective", "collective", "collective", "collective", "collective", "collective", "alltoall",
    "alltoall",
    "p2p_send", "probe", "probe", "wait", "wait", "wait", "wait", "collective", "collective",
    "collective", "collective", "collective", "collective", "collective", "rma", "rma", "rma", "rma",
    "rma_sync", "rma_sync", "rma_sync", "rma_sync", "rma_sync", "rma_sync", "rma_sync", "rma_sync", "rma_sync",
    "p2p_self", "p2p_self", "p2p_null", "p2p_recv"};

static double T[NF], B[NF];
static double N[NF];
static double alpha = 0.0, beta = 0.0, t_init = 0.0, injected = 0.0;
static char outdir[4096] = ".";

static double tsize(MPI_Datatype t) {
    int s = 0;
    PMPI_Type_size(t, &s);
    return (double)s;
}
static int csize(MPI_Comm c) {
    int s = 1;
    PMPI_Comm_size(c, &s);
    return s;
}
static void busy(double s) {
    if (s <= 0.0) return;
    injected += s;
    double t0 = PMPI_Wtime();
    while (PMPI_Wtime() - t0 < s) {
    }
}
static double lg(int p) { return p > 1 ? ceil(log2((double)p)) : 0.0; }
static int crank(MPI_Comm c) {
    int r = 0;
    PMPI_Comm_rank(c, &r);
    return r;
}
/* A-056: where a point-to-point call goes. 0: another rank (a message); 1: this rank (a local copy); 2: MPI_PROC_NULL (a no-op).
 * MPI_ANY_SOURCE and intercommunicators count as 0. */
static int peer_kind(int peer, MPI_Comm c) {
    if (peer == MPI_PROC_NULL) return 2;
    if (peer < 0) return 0;
    int inter = 0;
    PMPI_Comm_test_inter(c, &inter);
    return (!inter && peer == crank(c)) ? 1 : 0;
}
static int send_fn(int f, int k) { return k == 0 ? f : k == 1 ? F_SELF_SEND : F_NULL_P2P; }
static int recv_fn(int f, int k) { return k == 0 ? f : k == 1 ? F_SELF_RECV : F_NULL_P2P; }

#define BEGIN double _t0 = PMPI_Wtime()
#define END(f, bytes) (T[f] += PMPI_Wtime() - _t0, N[f] += 1.0, B[f] += (bytes))

static void setup(void) {
    const char *e;
    if ((e = getenv("MPICOUNT_DELAY_US"))) alpha = atof(e) * 1e-6;
    if ((e = getenv("MPICOUNT_DELAY_NS_PER_BYTE"))) beta = atof(e) * 1e-9;
    if ((e = getenv("MPICOUNT_DIR"))) snprintf(outdir, sizeof outdir, "%s", e);
    t_init = PMPI_Wtime();
}

int MPI_Init(int *argc, char ***argv) {
    int r = PMPI_Init(argc, argv);
    setup();
    return r;
}
int MPI_Init_thread(int *argc, char ***argv, int req, int *prov) {
    int r = PMPI_Init_thread(argc, argv, req, prov);
    setup();
    return r;
}

/* ---- point to point ---- */
int MPI_Send(const void *b, int n, MPI_Datatype t, int d, int tag, MPI_Comm c) {
    const int k = peer_kind(d, c);
    double by = k == 2 ? 0.0 : n * tsize(t);
    if (k == 0) busy(alpha + beta * by);
    BEGIN; int r = PMPI_Send(b, n, t, d, tag, c); END(send_fn(F_SEND, k), by); return r;
}
int MPI_Bsend(const void *b, int n, MPI_Datatype t, int d, int tag, MPI_Comm c) {
    const int k = peer_kind(d, c);
    double by = k == 2 ? 0.0 : n * tsize(t);
    if (k == 0) busy(alpha + beta * by);
    BEGIN; int r = PMPI_Bsend(b, n, t, d, tag, c); END(send_fn(F_BSEND, k), by); return r;
}
int MPI_Ssend(const void *b, int n, MPI_Datatype t, int d, int tag, MPI_Comm c) {
    const int k = peer_kind(d, c);
    double by = k == 2 ? 0.0 : n * tsize(t);
    if (k == 0) busy(alpha + beta * by);
    BEGIN; int r = PMPI_Ssend(b, n, t, d, tag, c); END(send_fn(F_SSEND, k), by); return r;
}
int MPI_Isend(const void *b, int n, MPI_Datatype t, int d, int tag, MPI_Comm c, MPI_Request *q) {
    const int k = peer_kind(d, c);
    double by = k == 2 ? 0.0 : n * tsize(t);
    if (k == 0) busy(alpha + beta * by);
    BEGIN; int r = PMPI_Isend(b, n, t, d, tag, c, q); END(send_fn(F_ISEND, k), by); return r;
}
int MPI_Sendrecv(const void *sb, int sn, MPI_Datatype st, int d, int stag, void *rb, int rn,
                 MPI_Datatype rt, int s, int rtag, MPI_Comm c, MPI_Status *status) {
    const int k = peer_kind(d, c), ks = peer_kind(s, c);
    double by = k == 2 ? 0.0 : sn * tsize(st);
    if (k == 0) busy(alpha + beta * by);
    MPI_Status own;   /* A-065: the received count needs a status even when the caller ignores it */
    MPI_Status *sp = status == MPI_STATUS_IGNORE ? &own : status;
    BEGIN; int r = PMPI_Sendrecv(sb, sn, st, d, stag, rb, rn, rt, s, rtag, c, sp);
    END(send_fn(F_SENDRECV, k), by);
    int cnt = 0;
    if (ks != 2 && r == MPI_SUCCESS && PMPI_Get_count(sp, rt, &cnt) != MPI_SUCCESS) cnt = 0;
    if (cnt == MPI_UNDEFINED) cnt = 0;
    const int fr = ks == 0 ? F_SENDRECV_RECV : recv_fn(F_RECV, ks);   /* receive side: no time of its own (the call's is above) */
    N[fr] += 1.0;
    B[fr] += ks == 2 ? 0.0 : cnt * tsize(rt);
    return r;
}
int MPI_Recv(void *b, int n, MPI_Datatype t, int s, int tag, MPI_Comm c, MPI_Status *st) {
    const int k = peer_kind(s, c);
    BEGIN; int r = PMPI_Recv(b, n, t, s, tag, c, st); END(recv_fn(F_RECV, k), k == 2 ? 0.0 : n * tsize(t)); return r;
}
int MPI_Irecv(void *b, int n, MPI_Datatype t, int s, int tag, MPI_Comm c, MPI_Request *q) {
    const int k = peer_kind(s, c);
    BEGIN; int r = PMPI_Irecv(b, n, t, s, tag, c, q); END(recv_fn(F_IRECV, k), k == 2 ? 0.0 : n * tsize(t)); return r;
}
int MPI_Wait(MPI_Request *q, MPI_Status *s) {
    BEGIN; int r = PMPI_Wait(q, s); END(F_WAIT, 0.0); return r;
}
int MPI_Waitall(int n, MPI_Request q[], MPI_Status s[]) {
    BEGIN; int r = PMPI_Waitall(n, q, s); END(F_WAITALL, 0.0); return r;
}
int MPI_Test(MPI_Request *q, int *flag, MPI_Status *s) {
    BEGIN; int r = PMPI_Test(q, flag, s); END(F_TEST, 0.0); return r;
}

/* ---- latency-bound collectives ---- */
#define COLL_DELAY(c) busy(alpha * lg(csize(c)))
int MPI_Allreduce(const void *sb, void *rb, int n, MPI_Datatype t, MPI_Op op, MPI_Comm c) {
    COLL_DELAY(c);
    BEGIN; int r = PMPI_Allreduce(sb, rb, n, t, op, c); END(F_ALLREDUCE, n * tsize(t)); return r;
}
int MPI_Iallreduce(const void *sb, void *rb, int n, MPI_Datatype t, MPI_Op op, MPI_Comm c,
                   MPI_Request *q) {
    COLL_DELAY(c);
    BEGIN; int r = PMPI_Iallreduce(sb, rb, n, t, op, c, q); END(F_IALLREDUCE, n * tsize(t)); return r;
}
int MPI_Reduce(const void *sb, void *rb, int n, MPI_Datatype t, MPI_Op op, int root, MPI_Comm c) {
    COLL_DELAY(c);
    BEGIN; int r = PMPI_Reduce(sb, rb, n, t, op, root, c); END(F_REDUCE, n * tsize(t)); return r;
}
int MPI_Bcast(void *b, int n, MPI_Datatype t, int root, MPI_Comm c) {
    COLL_DELAY(c);
    BEGIN; int r = PMPI_Bcast(b, n, t, root, c); END(F_BCAST, n * tsize(t)); return r;
}
int MPI_Barrier(MPI_Comm c) {
    COLL_DELAY(c);
    BEGIN; int r = PMPI_Barrier(c); END(F_BARRIER, 0.0); return r;
}
int MPI_Allgather(const void *sb, int sn, MPI_Datatype st, void *rb, int rn, MPI_Datatype rt,
                  MPI_Comm c) {
    COLL_DELAY(c);
    BEGIN; int r = PMPI_Allgather(sb, sn, st, rb, rn, rt, c); END(F_ALLGATHER, sb == MPI_IN_PLACE ? rn * tsize(rt) : sn * tsize(st)); return r;
}
int MPI_Allgatherv(const void *sb, int sn, MPI_Datatype st, void *rb, const int rc[], const int d[],
                   MPI_Datatype rt, MPI_Comm c) {
    COLL_DELAY(c);
    BEGIN; int r = PMPI_Allgatherv(sb, sn, st, rb, rc, d, rt, c); END(F_ALLGATHERV, sb == MPI_IN_PLACE ? rc[crank(c)] * tsize(rt) : sn * tsize(st)); return r;
}
int MPI_Gather(const void *sb, int sn, MPI_Datatype st, void *rb, int rn, MPI_Datatype rt, int root,
               MPI_Comm c) {
    COLL_DELAY(c);
    BEGIN; int r = PMPI_Gather(sb, sn, st, rb, rn, rt, root, c); END(F_GATHER, sb == MPI_IN_PLACE ? 0.0 : sn * tsize(st)); return r;
}
int MPI_Gatherv(const void *sb, int sn, MPI_Datatype st, void *rb, const int rc[], const int d[],
                MPI_Datatype rt, int root, MPI_Comm c) {
    COLL_DELAY(c);
    BEGIN; int r = PMPI_Gatherv(sb, sn, st, rb, rc, d, rt, root, c); END(F_GATHERV, sb == MPI_IN_PLACE ? 0.0 : sn * tsize(st)); return r;
}
int MPI_Scatter(const void *sb, int sn, MPI_Datatype st, void *rb, int rn, MPI_Datatype rt, int root,
                MPI_Comm c) {
    COLL_DELAY(c);
    BEGIN; int r = PMPI_Scatter(sb, sn, st, rb, rn, rt, root, c); END(F_SCATTER, rb == MPI_IN_PLACE ? 0.0 : rn * tsize(rt)); return r;
}
int MPI_Scatterv(const void *sb, const int sc[], const int d[], MPI_Datatype st, void *rb, int rn,
                 MPI_Datatype rt, int root, MPI_Comm c) {
    COLL_DELAY(c);
    BEGIN; int r = PMPI_Scatterv(sb, sc, d, st, rb, rn, rt, root, c); END(F_SCATTERV, rb == MPI_IN_PLACE ? 0.0 : rn * tsize(rt)); return r;
}

/* ---- all-to-all (transposes) ---- */
int MPI_Alltoall(const void *sb, int sn, MPI_Datatype st, void *rb, int rn, MPI_Datatype rt,
                 MPI_Comm c) {
    int p = csize(c);
    double by = sb == MPI_IN_PLACE ? (double)rn * (p - 1) * tsize(rt) : (double)sn * (p - 1) * tsize(st);   /* A-056 */
    busy(alpha * (p - 1) + beta * by);
    BEGIN; int r = PMPI_Alltoall(sb, sn, st, rb, rn, rt, c); END(F_ALLTOALL, by); return r;
}
int MPI_Alltoallv(const void *sb, const int sc[], const int sd[], MPI_Datatype st, void *rb,
                  const int rc[], const int rd[], MPI_Datatype rt, MPI_Comm c) {
    int p = csize(c), me = 0;
    PMPI_Comm_rank(c, &me);
    double by = 0.0;
    const int inplace = sb == MPI_IN_PLACE;   /* A-056: sc and st are ignored, the blocks are rc's */
    for (int i = 0; i < p; ++i)
        if (i != me) by += inplace ? rc[i] : sc[i];
    by *= inplace ? tsize(rt) : tsize(st);
    busy(alpha * (p - 1) + beta * by);
    BEGIN; int r = PMPI_Alltoallv(sb, sc, sd, st, rb, rc, rd, rt, c); END(F_ALLTOALLV, by); return r;
}

/* ---- O-008: the rest of what OpenFOAM's libPstream imports ---- */
int MPI_Issend(const void *b, int n, MPI_Datatype t, int d, int tag, MPI_Comm c, MPI_Request *q) {
    const int k = peer_kind(d, c);
    double by = k == 2 ? 0.0 : n * tsize(t);
    if (k == 0) busy(alpha + beta * by);
    BEGIN; int r = PMPI_Issend(b, n, t, d, tag, c, q); END(send_fn(F_ISSEND, k), by); return r;
}
int MPI_Probe(int src, int tag, MPI_Comm c, MPI_Status *st) {
    BEGIN; int r = PMPI_Probe(src, tag, c, st); END(F_PROBE, 0.0); return r;
}
int MPI_Iprobe(int src, int tag, MPI_Comm c, int *flag, MPI_Status *st) {
    BEGIN; int r = PMPI_Iprobe(src, tag, c, flag, st); END(F_IPROBE, 0.0); return r;
}
int MPI_Waitany(int n, MPI_Request q[], int *idx, MPI_Status *st) {
    BEGIN; int r = PMPI_Waitany(n, q, idx, st); END(F_WAITANY, 0.0); return r;
}
int MPI_Waitsome(int n, MPI_Request q[], int *out, int idx[], MPI_Status st[]) {
    BEGIN; int r = PMPI_Waitsome(n, q, out, idx, st); END(F_WAITSOME, 0.0); return r;
}
int MPI_Testall(int n, MPI_Request q[], int *flag, MPI_Status st[]) {
    BEGIN; int r = PMPI_Testall(n, q, flag, st); END(F_TESTALL, 0.0); return r;
}
int MPI_Testsome(int n, MPI_Request q[], int *out, int idx[], MPI_Status st[]) {
    BEGIN; int r = PMPI_Testsome(n, q, out, idx, st); END(F_TESTSOME, 0.0); return r;
}
int MPI_Ibarrier(MPI_Comm c, MPI_Request *q) {
    COLL_DELAY(c);
    BEGIN; int r = PMPI_Ibarrier(c, q); END(F_IBARRIER, 0.0); return r;
}
int MPI_Iallgather(const void *sb, int sn, MPI_Datatype st, void *rb, int rn, MPI_Datatype rt, MPI_Comm c,
                   MPI_Request *q) {
    COLL_DELAY(c);
    BEGIN; int r = PMPI_Iallgather(sb, sn, st, rb, rn, rt, c, q); END(F_IALLGATHER, sb == MPI_IN_PLACE ? rn * tsize(rt) : sn * tsize(st)); return r;
}
int MPI_Igather(const void *sb, int sn, MPI_Datatype st, void *rb, int rn, MPI_Datatype rt, int root,
                MPI_Comm c, MPI_Request *q) {
    COLL_DELAY(c);
    BEGIN; int r = PMPI_Igather(sb, sn, st, rb, rn, rt, root, c, q); END(F_IGATHER, sb == MPI_IN_PLACE ? 0.0 : sn * tsize(st)); return r;
}
int MPI_Ireduce(const void *sb, void *rb, int n, MPI_Datatype t, MPI_Op op, int root, MPI_Comm c,
                MPI_Request *q) {
    COLL_DELAY(c);
    BEGIN; int r = PMPI_Ireduce(sb, rb, n, t, op, root, c, q); END(F_IREDUCE, n * tsize(t)); return r;
}
int MPI_Iscatter(const void *sb, int sn, MPI_Datatype st, void *rb, int rn, MPI_Datatype rt, int root,
                 MPI_Comm c, MPI_Request *q) {
    COLL_DELAY(c);
    BEGIN; int r = PMPI_Iscatter(sb, sn, st, rb, rn, rt, root, c, q); END(F_ISCATTER, rb == MPI_IN_PLACE ? 0.0 : rn * tsize(rt)); return r;
}
int MPI_Scan(const void *sb, void *rb, int n, MPI_Datatype t, MPI_Op op, MPI_Comm c) {
    COLL_DELAY(c);
    BEGIN; int r = PMPI_Scan(sb, rb, n, t, op, c); END(F_SCAN, n * tsize(t)); return r;
}
int MPI_Exscan(const void *sb, void *rb, int n, MPI_Datatype t, MPI_Op op, MPI_Comm c) {
    COLL_DELAY(c);
    BEGIN; int r = PMPI_Exscan(sb, rb, n, t, op, c); END(F_EXSCAN, n * tsize(t)); return r;
}
int MPI_Put(const void *o, int on, MPI_Datatype ot, int tr, MPI_Aint td, int tn, MPI_Datatype tt, MPI_Win w) {
    double by = on * tsize(ot);
    busy(alpha + beta * by);
    BEGIN; int r = PMPI_Put(o, on, ot, tr, td, tn, tt, w); END(F_PUT, by); return r;
}
int MPI_Get(void *o, int on, MPI_Datatype ot, int tr, MPI_Aint td, int tn, MPI_Datatype tt, MPI_Win w) {
    double by = on * tsize(ot);
    busy(alpha + beta * by);
    BEGIN; int r = PMPI_Get(o, on, ot, tr, td, tn, tt, w); END(F_GET, by); return r;
}
int MPI_Accumulate(const void *o, int on, MPI_Datatype ot, int tr, MPI_Aint td, int tn, MPI_Datatype tt, MPI_Op op,
                   MPI_Win w) {
    double by = on * tsize(ot);
    busy(alpha + beta * by);
    BEGIN; int r = PMPI_Accumulate(o, on, ot, tr, td, tn, tt, op, w); END(F_ACCUMULATE, by); return r;
}
int MPI_Fetch_and_op(const void *o, void *res, MPI_Datatype t, int tr, MPI_Aint td, MPI_Op op, MPI_Win w) {
    busy(alpha);
    BEGIN; int r = PMPI_Fetch_and_op(o, res, t, tr, td, op, w); END(F_FETCH_AND_OP, tsize(t)); return r;
}

/* one-sided epoch synchronisation: counted, no bytes, no injected delay */
#define RMA_SYNC(F, call) BEGIN; int r = call; END(F, 0.0); return r
int MPI_Win_lock(int lt, int rank, int as, MPI_Win w) { RMA_SYNC(F_WIN_LOCK, PMPI_Win_lock(lt, rank, as, w)); }
int MPI_Win_unlock(int rank, MPI_Win w) { RMA_SYNC(F_WIN_UNLOCK, PMPI_Win_unlock(rank, w)); }
int MPI_Win_lock_all(int as, MPI_Win w) { RMA_SYNC(F_WIN_LOCK_ALL, PMPI_Win_lock_all(as, w)); }
int MPI_Win_unlock_all(MPI_Win w) { RMA_SYNC(F_WIN_UNLOCK_ALL, PMPI_Win_unlock_all(w)); }
int MPI_Win_flush(int rank, MPI_Win w) { RMA_SYNC(F_WIN_FLUSH, PMPI_Win_flush(rank, w)); }
int MPI_Win_flush_all(MPI_Win w) { RMA_SYNC(F_WIN_FLUSH_ALL, PMPI_Win_flush_all(w)); }
int MPI_Win_flush_local(int rank, MPI_Win w) { RMA_SYNC(F_WIN_FLUSH_LOCAL, PMPI_Win_flush_local(rank, w)); }
int MPI_Win_flush_local_all(MPI_Win w) { RMA_SYNC(F_WIN_FLUSH_LOCAL_ALL, PMPI_Win_flush_local_all(w)); }
int MPI_Win_sync(MPI_Win w) { RMA_SYNC(F_WIN_SYNC, PMPI_Win_sync(w)); }

/* ---- report ---- */
int MPI_Finalize(void) {
    int rank = 0, size = 1;
    PMPI_Comm_rank(MPI_COMM_WORLD, &rank);
    PMPI_Comm_size(MPI_COMM_WORLD, &size);
    const int K = 3 * NF + 3;
    double loc[3 * NF + 3], mn[3 * NF + 3], mx[3 * NF + 3], sm[3 * NF + 3];
    double mpi_time = 0.0;
    for (int f = 0; f < NF; ++f) {
        loc[f] = N[f];
        loc[NF + f] = B[f];
        loc[2 * NF + f] = T[f];
        mpi_time += T[f];
    }
    loc[3 * NF] = PMPI_Wtime() - t_init;
    loc[3 * NF + 1] = mpi_time;
    loc[3 * NF + 2] = injected;
    PMPI_Reduce(loc, mn, K, MPI_DOUBLE, MPI_MIN, 0, MPI_COMM_WORLD);
    PMPI_Reduce(loc, mx, K, MPI_DOUBLE, MPI_MAX, 0, MPI_COMM_WORLD);
    PMPI_Reduce(loc, sm, K, MPI_DOUBLE, MPI_SUM, 0, MPI_COMM_WORLD);
    if (rank == 0) {
        char path[4200];
        snprintf(path, sizeof path, "%s/mpicount.json", outdir);
        FILE *f = fopen(path, "w");
        if (f) {
            fprintf(f, "{\n  \"tool\": \"mpicount\", \"ranks\": %d,\n", size);
            fprintf(f, "  \"injected\": {\"alpha_us\": %.6g, \"beta_ns_per_byte\": %.6g},\n", alpha * 1e6, beta * 1e9);
            const char *tot[3] = {"wall_s", "mpi_time_s", "injected_delay_s"};
            fprintf(f, "  \"totals_per_rank\": {");
            for (int k = 0; k < 3; ++k)
                fprintf(f, "%s\n    \"%s\": {\"min\": %.9g, \"mean\": %.9g, \"max\": %.9g}", k ? "," : "", tot[k],
                        mn[3 * NF + k], sm[3 * NF + k] / size, mx[3 * NF + k]);
            fprintf(f, "\n  },\n  \"functions\": {");
            int first = 1;
            for (int g = 0; g < NF; ++g) {
                if (mx[g] == 0.0) continue;
                fprintf(f, "%s\n    \"%s\": {\"category\": \"%s\", \"calls\": {\"min\": %.0f, \"mean\": %.6g, \"max\": %.0f}, "
                           "\"bytes\": {\"mean\": %.6g, \"max\": %.6g}, \"time_s\": {\"mean\": %.6g, \"max\": %.6g}}",
                        first ? "" : ",", NAME[g], CAT[g], mn[g], sm[g] / size, mx[g], sm[NF + g] / size,
                        mx[NF + g], sm[2 * NF + g] / size, mx[2 * NF + g]);
                first = 0;
            }
            fprintf(f, "\n  }\n}\n");
            fclose(f);
        } else {
            fprintf(stderr, "mpicount: cannot write %s\n", path);
        }
    }
    return PMPI_Finalize();
}

#include "fieldio.hpp"
#include <cstdio>
#include <cstring>
#include <filesystem>
#include <system_error>
#include <vector>

namespace core {

static void check(int rc, const char* what, const std::string& path, const Decomp& d) {
    if (rc == MPI_SUCCESS) return;
    char msg[MPI_MAX_ERROR_STRING];
    int len;
    MPI_Error_string(rc, msg, &len);
    std::fprintf(stderr, "[rank %d] %s %s: %s\n", d.rank, what, path.c_str(), msg);
    MPI_Abort(d.comm, 1);
}

// Two MPI datatypes describe the transfer (MPI_ORDER_C: the LAST index is
// fastest, so the order is z, y, x):
//  - fileType: where this rank's box sits inside the global array in the file;
//  - memType:  the interior of the ghosted array in memory (skips the ghosts).
struct BoxTypes {
    MPI_Datatype fileType, memType;
    BoxTypes(const Decomp& d) {
        int gsz[3] = {d.gn[2], d.gn[1], d.gn[0]};
        int lsz[3] = {d.n[2], d.n[1], d.n[0]};
        int start[3] = {d.off[2], d.off[1], d.off[0]};
        MPI_Type_create_subarray(3, gsz, lsz, start, MPI_ORDER_C, MPI_DOUBLE, &fileType);
        MPI_Type_commit(&fileType);
        int msz[3] = {d.n[2] + 2, d.n[1] + 2, d.n[0] + 2};
        int one[3] = {1, 1, 1};
        MPI_Type_create_subarray(3, msz, lsz, one, MPI_ORDER_C, MPI_DOUBLE, &memType);
        MPI_Type_commit(&memType);
    }
    ~BoxTypes() {
        MPI_Type_free(&fileType);
        MPI_Type_free(&memType);
    }
};

void writeFieldsFile(const std::string& file, std::initializer_list<const Field*> fields, const Decomp& d, bool durable) {
    BoxTypes t(d);
    const MPI_Offset block = MPI_Offset(d.gn[0]) * d.gn[1] * d.gn[2] * sizeof(double);
    MPI_File fh;
    check(MPI_File_open(d.comm, file.c_str(), MPI_MODE_CREATE | MPI_MODE_WRONLY,
                        MPI_INFO_NULL, &fh), "open", file, d);
    check(MPI_File_set_size(fh, 0), "truncate", file, d);   // drop any old, longer file
    MPI_Offset disp = 0;
    for (const Field* f : fields) {
        check(MPI_File_set_view(fh, disp, MPI_DOUBLE, t.fileType, "native", MPI_INFO_NULL),
              "set_view", file, d);
        check(MPI_File_write_all(fh, f->v.data(), 1, t.memType, MPI_STATUS_IGNORE),
              "write", file, d);
        disp += block;
    }
    if (durable) check(MPI_File_sync(fh), "sync", file, d);   // collective
    check(MPI_File_close(&fh), "close", file, d);              // collective: every rank's data is in the file
    // A-061 (A4): the file must hold every block (a short write on a full disk is not always an error from write_all). Checked
    // after the collective close, on rank 0: before it, MPI_File_get_size on one rank need not see the other ranks' writes.
    long long size = -1;
    if (d.rank == 0) {
        std::error_code ec;
        const auto n = std::filesystem::file_size(file, ec);
        size = ec ? -1 : (long long)n;
    }
    MPI_Bcast(&size, 1, MPI_LONG_LONG, 0, d.comm);
    if (size != (long long)disp) {
        if (d.rank == 0)
            std::fprintf(stderr, "[rank 0] write %s: size %lld bytes after writing, expected %lld\n", file.c_str(), size,
                         (long long)disp);
        MPI_Abort(d.comm, 1);
    }
}

void writeFields(const std::string& path, std::initializer_list<const Field*> fields,
                 const Decomp& d, bool durable) {
    const std::string tmp = path + ".tmp";   // A-056: written whole, then renamed over path
    writeFieldsFile(tmp, fields, d, durable);
    int ok = 1;
    if (d.rank == 0) {
        std::error_code ec;
        std::filesystem::rename(tmp, path, ec);
        if (ec) {
            std::fprintf(stderr, "[rank 0] rename %s -> %s: %s\n", tmp.c_str(), path.c_str(), ec.message().c_str());
            ok = 0;
        }
    }
    MPI_Bcast(&ok, 1, MPI_INT, 0, d.comm);
    if (!ok) MPI_Abort(d.comm, 1);
}

std::uint64_t fieldsChecksum(std::initializer_list<const Field*> fields, const Decomp& d) {
    auto mix = [](std::uint64_t x) {   // splitmix64's finaliser
        x ^= x >> 30; x *= 0xBF58476D1CE4E5B9ull; x ^= x >> 27; x *= 0x94D049BB133111EBull; x ^= x >> 31;
        return x;
    };
    std::uint64_t s = 0;
    std::uint64_t q = 0;
    for (const Field* f : fields) {
        for (int k = 0; k < d.n[2]; ++k)
            for (int j = 0; j < d.n[1]; ++j)
                for (int i = 0; i < d.n[0]; ++i) {
                    const std::uint64_t g = ((q * std::uint64_t(d.gn[2]) + std::uint64_t(d.off[2] + k)) * std::uint64_t(d.gn[1]) +
                                             std::uint64_t(d.off[1] + j)) * std::uint64_t(d.gn[0]) + std::uint64_t(d.off[0] + i);
                    const double v = (*f)(i, j, k);
                    std::uint64_t b;
                    std::memcpy(&b, &v, sizeof b);
                    s += mix(mix(g) ^ b);
                }
        ++q;
    }
    std::uint64_t tot = 0;
    MPI_Allreduce(&s, &tot, 1, MPI_UINT64_T, MPI_SUM, d.comm);
    return tot;
}

void readFields(const std::string& path, std::initializer_list<Field*> fields,
                const Decomp& d) {
    BoxTypes t(d);
    const MPI_Offset block = MPI_Offset(d.gn[0]) * d.gn[1] * d.gn[2] * sizeof(double);
    MPI_File fh;
    check(MPI_File_open(d.comm, path.c_str(), MPI_MODE_RDONLY, MPI_INFO_NULL, &fh),
          "open", path, d);
    MPI_Offset size = -1;
    check(MPI_File_get_size(fh, &size), "get_size", path, d);   // A-061 (A4)
    if (size != block * MPI_Offset(fields.size())) {
        if (d.rank == 0)
            std::fprintf(stderr, "readFields %s: size %lld bytes, expected %lld\n",
                         path.c_str(), (long long)size, (long long)(block * fields.size()));
        MPI_Abort(d.comm, 1);
    }
    MPI_Offset disp = 0;
    for (Field* f : fields) {
        check(MPI_File_set_view(fh, disp, MPI_DOUBLE, t.fileType, "native", MPI_INFO_NULL),
              "set_view", path, d);
        check(MPI_File_read_all(fh, f->v.data(), 1, t.memType, MPI_STATUS_IGNORE),
              "read", path, d);
        disp += block;
    }
    check(MPI_File_close(&fh), "close", path, d);   // A-061 (A4)
}

}  // namespace core

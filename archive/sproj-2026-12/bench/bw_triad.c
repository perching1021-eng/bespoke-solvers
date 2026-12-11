/*
 * bw_triad: measure sustainable memory bandwidth B for the roofline (STREAM-style triad
 * a[i] = b[i] + s*c[i]). Own minimal implementation, not the official STREAM code.
 *
 * Build: gcc -O3 -march=native -fopenmp bench/bw_triad.c -o bench/bw_triad
 * Run:   OMP_NUM_THREADS=1 OMP_PROC_BIND=close bench/bw_triad
 *        OMP_NUM_THREADS=<physical cores> OMP_PROC_BIND=spread bench/bw_triad
 * Compare the two: a laptop usually saturates its memory bandwidth with only a few
 * cores, which is exactly why OpenFOAM's single-node strong scaling flattens.
 */
#include <omp.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv)
{
    long n = argc > 1 ? atol(argv[1]) : 20000000L;   /* 3 arrays x 8 B x n = 480 MB */
    int reps = 10;
    double *a = malloc(n * sizeof *a), *b = malloc(n * sizeof *b), *c = malloc(n * sizeof *c);
    if (!a || !b || !c) { fprintf(stderr, "allocation failed\n"); return 1; }
    #pragma omp parallel for schedule(static)
    for (long i = 0; i < n; i++) { a[i] = 0.0; b[i] = 1.0; c[i] = 2.0; }   /* first touch */

    double best = 1e30, s = 3.0;
    for (int r = 0; r < reps; r++) {
        double t0 = omp_get_wtime();
        #pragma omp parallel for schedule(static)
        for (long i = 0; i < n; i++) a[i] = b[i] + s * c[i];
        double t = omp_get_wtime() - t0;
        if (r > 0 && t < best) best = t;   /* skip the first (page faults) */
    }
    double gb3 = 3.0 * 8.0 * n / best / 1e9;   /* counted traffic: read b, c; write a */
    double gb4 = 4.0 * 8.0 * n / best / 1e9;   /* incl. write-allocate read of a */
    printf("threads=%d  n=%ld  best=%.4f s  triad bandwidth: %.1f GB/s (3 streams), %.1f GB/s (incl. write-allocate)\n",
           omp_get_max_threads(), n, best, gb3, gb4);
    printf("check: a[n/2]=%.1f (expect 7.0)\n", a[n / 2]);
    free(a); free(b); free(c);
    return 0;
}

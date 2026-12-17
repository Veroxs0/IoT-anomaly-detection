/* Laptop-side benchmark harness for the exported IDS model (the SAME model .c file that is flashed onto the ESP32).
 * usage: ids_bench rows.bin n_rows n_inputs warmup_passes rate_flows_per_s out.csv
 * - rows.bin: float32 row-major. rate 0 = no pacing (run flat out); rate>0 = flows "arrive" on a fixed schedule and
 *   latency is measured from the scheduled arrival, so a device that cannot keep up shows a growing backlog.
 * - Writes one CSV line per flow of the final pass: row,raw_score,service_ns,latency_ns,nodes_visited
 * - Prints one SUMMARY line on stdout.  Portable: Linux, macOS, Windows (MinGW / zig cc). */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#ifdef _WIN32
#include <windows.h>
static int64_t now_ns(void) { static LARGE_INTEGER f; LARGE_INTEGER c; if (!f.QuadPart) QueryPerformanceFrequency(&f); QueryPerformanceCounter(&c); return (int64_t)((double)c.QuadPart * 1e9 / (double)f.QuadPart); }
static int64_t cpu_ns(void) { FILETIME c, e, k, u; GetProcessTimes(GetCurrentProcess(), &c, &e, &k, &u); return (int64_t)((((uint64_t)k.dwHighDateTime << 32 | k.dwLowDateTime) + ((uint64_t)u.dwHighDateTime << 32 | u.dwLowDateTime)) * 100ULL); }
static void sleep_ns(int64_t ns) { if (ns > 1000000) Sleep((DWORD)(ns / 1000000)); }
#else
#define _POSIX_C_SOURCE 200809L
#include <time.h>
static int64_t now_ns(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return (int64_t)t.tv_sec * 1000000000LL + t.tv_nsec; }
static int64_t cpu_ns(void) { struct timespec t; clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &t); return (int64_t)t.tv_sec * 1000000000LL + t.tv_nsec; }
static void sleep_ns(int64_t ns) { if (ns > 0) { struct timespec t; t.tv_sec = ns / 1000000000LL; t.tv_nsec = ns % 1000000000LL; nanosleep(&t, NULL); } }
#endif
float ids_raw_score(const float *x);
unsigned long ids_visited_nodes(void);

int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "usage: %s rows.bin n d warmup rate out.csv\n", argv[0]); return 2; }
    int n = atoi(argv[2]), d = atoi(argv[3]), warm = atoi(argv[4]); double rate = atof(argv[5]);
    FILE *f = fopen(argv[1], "rb"); if (!f) { fprintf(stderr, "cannot open %s\n", argv[1]); return 3; }
    float *X = (float *)malloc(sizeof(float) * (size_t)n * d);
    if (!X || fread(X, sizeof(float), (size_t)n * d, f) != (size_t)n * d) { fprintf(stderr, "short read\n"); return 4; }
    fclose(f);
    float *raw = (float *)malloc(sizeof(float) * n); int64_t *svc = (int64_t *)malloc(8 * (size_t)n), *lat = (int64_t *)malloc(8 * (size_t)n);
    unsigned long *nodes = (unsigned long *)malloc(sizeof(unsigned long) * n);
    for (int p = 0; p < warm; p++) for (int i = 0; i < n; i++) raw[i] = ids_raw_score(X + (size_t)i * d);   /* warm caches, unpaced */
    int64_t t_start = now_ns(), c_start = cpu_ns();
    for (int i = 0; i < n; i++) {
        int64_t arrive = rate > 0 ? t_start + (int64_t)((double)i * 1e9 / rate) : 0;
        if (rate > 0) { int64_t w = arrive - now_ns(); if (w > 0) sleep_ns(w); }
        unsigned long v0 = ids_visited_nodes();
        int64_t t0 = now_ns(); raw[i] = ids_raw_score(X + (size_t)i * d); int64_t t1 = now_ns();
        svc[i] = t1 - t0; lat[i] = rate > 0 ? t1 - arrive : svc[i]; nodes[i] = ids_visited_nodes() - v0;
    }
    int64_t wall = now_ns() - t_start, cpu = cpu_ns() - c_start;
    FILE *o = fopen(argv[6], "w"); if (!o) return 5;
    fprintf(o, "row,raw,service_ns,latency_ns,nodes\n");
    for (int i = 0; i < n; i++) fprintf(o, "%d,%.9g,%lld,%lld,%lu\n", i, raw[i], (long long)svc[i], (long long)lat[i], nodes[i]);
    fclose(o);
    printf("SUMMARY n=%d wall_ns=%lld cpu_ns=%lld\n", n, (long long)wall, (long long)cpu);
    return 0;
}

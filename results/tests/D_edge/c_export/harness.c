
#include <stdio.h>
#include <stdlib.h>
float ids_raw_score(const float *x); unsigned long ids_visited_nodes(void);
int main(int argc, char **argv) {
    FILE *f = fopen(argv[1], "rb"); int n = atoi(argv[2]), d = atoi(argv[3]);
    float *x = malloc(sizeof(float) * d);
    for (int i = 0; i < n; i++) { if (fread(x, sizeof(float), d, f) != (size_t)d) return 1; printf("%.9g\n", ids_raw_score(x)); }
    fprintf(stderr, "visited %lu\n", ids_visited_nodes()); return 0;
}

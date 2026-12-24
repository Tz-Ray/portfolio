/* Water flowing past a ball, on a grid of small cubes (lattice Boltzmann, 19 directions, two relaxation rates).
 *
 *   mkdir -p scenes/data && cc -O3 -march=native -ffast-math -fopenmp scenes/wake.c -o wake -lm
 *   ./wake scenes/data/wake 1034 5200       where to save, and at which steps
 *
 * It takes about ten minutes. scenes/wake.py draws what it saves.
 */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { NX = 216, NY = 80, NZ = 80, Q = 19 };
static const float U = 0.1f, RE = 650.0f, D = 20.0f, CX = 32.0f;
static const int C[Q][3] = { {0,0,0}, {1,0,0},{-1,0,0}, {0,1,0},{0,-1,0}, {0,0,1},{0,0,-1}, {1,1,0},{-1,-1,0}, {1,-1,0},{-1,1,0},
                             {1,0,1},{-1,0,-1}, {1,0,-1},{-1,0,1}, {0,1,1},{0,-1,-1}, {0,1,-1},{0,-1,1} };
#define OPP(i) ((i) ? (((i) - 1) ^ 1) + 1 : 0)
#define AT(x, y, z) ((size_t)(z) * NY * NX + (size_t)(y) * NX + (x))
static float W[Q], *f[Q], *g[Q], *u[3];
static unsigned char *solid, *slow;

static inline float eq(int i, float r, float a, float b, float c) {
    float e = C[i][0] * a + C[i][1] * b + C[i][2] * c;
    return W[i] * r * (1 + 3 * e + 4.5f * e * e - 1.5f * (a * a + b * b + c * c));
}

int main(int argc, char **argv) {
    int steps = 0;
    for (int i = 2; i < argc; i++) if (atoi(argv[i]) > steps) steps = atoi(argv[i]);
    size_t n = (size_t)NX * NY * NZ;
    for (int i = 0; i < Q; i++) { W[i] = i == 0 ? 1 / 3.f : i < 7 ? 1 / 18.f : 1 / 36.f; f[i] = malloc(n * 4); g[i] = malloc(n * 4); }
    for (int k = 0; k < 3; k++) u[k] = calloc(n, 4);
    solid = calloc(n, 1); slow = calloc((size_t)NY * NZ, 1);
    #pragma omp parallel for
    for (int z = 0; z < NZ; z++) for (int y = 0; y < NY; y++) for (int x = 0; x < NX; x++) {
        float a = x - CX, b = y - (NY - 1) / 2.f, c = z - (NZ - 1) / 2.f;
        solid[AT(x, y, z)] = a * a + b * b + c * c < D * D / 4;
        if (b * b + c * c < (D / 2 + 3) * (D / 2 + 3)) slow[z * NY + y] = 1;
        for (int i = 0; i < Q; i++) f[i][AT(x, y, z)] = g[i][AT(x, y, z)] = eq(i, 1, solid[AT(x, y, z)] ? 0 : U, 0, 0);
    }
    const float nu = U * D / RE, tp = 3 * nu + 0.5f, quarter = 0.1875f;
    float wp[NX];                         /* the water is thicker where it comes in and near the way out, which keeps both ends calm */
    for (int x = 0; x < NX; x++) { float s = fmaxf(fmaxf(0, (x - (NX - 32)) / 32.f), (12 - x) / 12.f), h = 3 * nu * (1 + 40 * s * s); wp[x] = 1 / (h + 0.5f); }
    printf("nu %.5f tau %.4f, a ball width takes %.0f steps\n", nu, tp, D / U); fflush(stdout);
    for (int t = 1; t <= steps; t++) {
        const float side = t < 1050 ? 0.10f * U * sinf(t * 0.006f) : 0;     /* a nudge, so that the wake need not wait for rounding errors */
        #pragma omp parallel for schedule(dynamic, 4)
        for (int z = 1; z < NZ - 1; z++) for (int y = 1; y < NY - 1; y++) {
            float p[Q][NX];
            for (int i = 0; i < Q; i++) memcpy(p[i] + 1, f[i] + AT(1 - C[i][0], y - C[i][1], z - C[i][2]), (NX - 2) * 4);
            if (slow[z * NY + y]) for (int x = 1; x < NX - 1; x++) for (int i = 1; i < Q; i++)
                if (solid[AT(x - C[i][0], y - C[i][1], z - C[i][2])]) p[i][x] = f[OPP(i)][AT(x, y, z)];
            size_t o = AT(0, y, z);
            float *restrict ux = u[0] + o, *restrict uy = u[1] + o, *restrict uz = u[2] + o;
            float r[NX];
            float a[NX], b[NX], c[NX];
            memset(r, 0, sizeof r); memset(a, 0, sizeof a); memset(b, 0, sizeof b); memset(c, 0, sizeof c);
            for (int i = 0; i < Q; i++) {
                const float *q = p[i], cx = C[i][0], cy = C[i][1], cz = C[i][2];
                for (int x = 1; x < NX - 1; x++) { r[x] += q[x]; a[x] += cx * q[x]; b[x] += cy * q[x]; c[x] += cz * q[x]; }
            }
            for (int x = 1; x < NX - 1; x++) { float s = 1 / r[x]; ux[x] = a[x] * s; uy[x] = b[x] * s; uz[x] = c[x] * s; }
            float t2[6][NX], w1[NX], w2[NX];             /* eddies too small for the grid thicken the water where it shears (Smagorinsky) */
            memset(t2, 0, sizeof t2);
            for (int i = 1; i < Q; i++) {
                const float *q = p[i], cx = C[i][0], cy = C[i][1], cz = C[i][2];
                #pragma omp simd
                for (int x = 1; x < NX - 1; x++) {
                    float n = q[x] - eq(i, r[x], ux[x], uy[x], uz[x]);
                    t2[0][x] += cx * cx * n; t2[1][x] += cy * cy * n; t2[2][x] += cz * cz * n;
                    t2[3][x] += cx * cy * n; t2[4][x] += cx * cz * n; t2[5][x] += cy * cz * n;
                }
            }
            #pragma omp simd
            for (int x = 1; x < NX - 1; x++) {
                float m = t2[0][x] * t2[0][x] + t2[1][x] * t2[1][x] + t2[2][x] * t2[2][x] + 2 * (t2[3][x] * t2[3][x] + t2[4][x] * t2[4][x] + t2[5][x] * t2[5][x]);
                float k = 1 / wp[x], h = 0.5f * (k + sqrtf(k * k + 0.2f * sqrtf(m) / r[x]));
                w1[x] = 1 / h; w2[x] = 1 / (0.5f + quarter / (h - 0.5f));
            }
            #pragma omp simd
            for (int x = 1; x < NX - 1; x++) g[0][o + x] = p[0][x] - w1[x] * (p[0][x] - eq(0, r[x], ux[x], uy[x], uz[x]));
            for (int i = 1; i < Q; i += 2) {
                float *restrict ga = g[i] + o, *restrict gb = g[i + 1] + o;
                const float cx = C[i][0], cy = C[i][1], cz = C[i][2], w = W[i];
                #pragma omp simd
                for (int x = 1; x < NX - 1; x++) {
                    float e = cx * ux[x] + cy * uy[x] + cz * uz[x], v = ux[x] * ux[x] + uy[x] * uy[x] + uz[x] * uz[x];
                    float even = w * r[x] * (1 + 4.5f * e * e - 1.5f * v), odd = w * r[x] * 3 * e;
                    float a = p[i][x], b = p[i + 1][x], s = w1[x] * ((a + b) * 0.5f - even), d = w2[x] * ((a - b) * 0.5f - odd);
                    ga[x] = a - s - d; gb[x] = b - s + d;
                }
            }
            if (slow[z * NY + y]) for (int x = 1; x < NX - 1; x++) if (solid[o + x]) { ux[x] = uy[x] = uz[x] = 0; for (int i = 0; i < Q; i++) g[i][o + x] = W[i]; }
        }
        for (int z = 1; z < NZ - 1; z++) for (int y = 1; y < NY - 1; y++) {
            size_t in = AT(0, y, z), out = AT(NX - 1, y, z), o = out - 1;
            float r = 0, a = u[0][o], b = u[1][o], c = u[2][o];
            for (int i = 0; i < Q; i++) r += g[i][o];
            for (int i = 0; i < Q; i++) {
                g[i][in] = eq(i, 1, U, side, side * 0.4f);                            /* the water comes in here */
                g[i][out] = g[i][o] + eq(i, 1, a, b, c) - eq(i, r, a, b, c);          /* and leaves here, at normal pressure */
            }
        }
        #pragma omp parallel for
        for (int i = 0; i < Q; i++) {                                                 /* what leaves at one side comes back at the other */
            for (int z = 1; z < NZ - 1; z++) { memcpy(g[i] + AT(0, 0, z), g[i] + AT(0, NY - 2, z), NX * 4); memcpy(g[i] + AT(0, NY - 1, z), g[i] + AT(0, 1, z), NX * 4); }
            memcpy(g[i] + AT(0, 0, 0), g[i] + AT(0, 0, NZ - 2), (size_t)NX * NY * 4); memcpy(g[i] + AT(0, 0, NZ - 1), g[i] + AT(0, 0, 1), (size_t)NX * NY * 4);
        }
        for (int i = 0; i < Q; i++) { float *s = f[i]; f[i] = g[i]; g[i] = s; }
        if (t % 200 == 0) {
            double most = 0;
            for (size_t o = 0; o < n; o += 7) { double v = u[0][o] * u[0][o] + u[1][o] * u[1][o] + u[2][o] * u[2][o]; if (v > most) most = v; }
            printf("%d of %d, fastest %.2f\n", t, steps, sqrt(most) / U); fflush(stdout);
            if (most > 0.09 || most == 0) { puts("broke down"); return 1; }
        }
        for (int i = 2; i < argc; i++) if (atoi(argv[i]) == t) {
            char name[512]; snprintf(name, sizeof name, "%s.%d", argv[1], t);
            FILE *h = fopen(name, "wb");
            if (!h) { perror(name); return 1; }
            for (int k = 0; k < 3; k++) fwrite(u[k], 4, n, h);
            fclose(h);
        }
    }
    return 0;
}

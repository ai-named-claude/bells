/* The same as Net.areas in nets.py (the reference; test_kernel in test_nets.py compares them), only faster.
   gcc -O2 -shared -fPIC -o kernel.so kernel.c -lm */
#include <math.h>
#include <string.h>
#define M 64
static const double PI = 3.14159265358979323846;
typedef struct { double px, py, ux, uy; } Line;

static double region(const Line *l, int m, double R, double *lo, double *hi, int *vis) {
    double area = 0, ang[2 * M]; int out[2 * M], ne = 0, any = 0;
    for (int i = 0; i < m; i++) {
        vis[i] = 0;
        double px = l[i].px, py = l[i].py, ux = l[i].ux, uy = l[i].uy, b = px * ux + py * uy;
        double d = b * b - (px * px + py * py - R * R);
        if (d <= 0) { if (ux * -py + uy * px < 0) { memset(vis, 0, m * sizeof(int)); return 0; } continue; }
        double q = sqrt(d), a = -b - q, z = -b + q; int ra = 1, rz = 1;
        for (int j = 0; j < m; j++) if (j != i) {
            double vx = l[j].ux, vy = l[j].uy, c0 = vx * (py - l[j].py) - vy * (px - l[j].px), c1 = vx * uy - vy * ux;
            if (fabs(c1) < 1e-14) { if (c0 < 0 || (c0 == 0 && j < i)) { z = a - 1; break; } continue; }
            double s = -c0 / c1;
            if (c1 > 0) { if (s > a) { a = s; ra = 0; } } else if (s < z) { z = s; rz = 0; }
            if (z <= a) break;
        }
        if (z <= a) continue;
        vis[i] = 1; any = 1; lo[i] = a; hi[i] = z;
        double x1 = px + a * ux, y1 = py + a * uy, x2 = px + z * ux, y2 = py + z * uy;
        area += (x1 * y2 - x2 * y1) / 2;
        if (ra) { ang[ne] = atan2(y1, x1); out[ne++] = 0; }
        if (rz) { ang[ne] = atan2(y2, x2); out[ne++] = 1; }
    }
    if (!any) {
        for (int i = 0; i < m; i++) if (l[i].ux * -l[i].py + l[i].uy * l[i].px < R - 1e-12) return 0;
        return PI * R * R;
    }
    for (int i = 1; i < ne; i++) for (int j = i; j > 0 && (ang[j] < ang[j-1] || (ang[j] == ang[j-1] && out[j] < out[j-1])); j--) {
        double t = ang[j]; ang[j] = ang[j-1]; ang[j-1] = t; int o = out[j]; out[j] = out[j-1]; out[j-1] = o; }
    for (int k = 0; k < ne; k++) if (out[k]) {
        double w = fmod(ang[(k + 1) % ne] - ang[k], 2 * PI); if (w < 0) w += 2 * PI;
        area += R * R * w / 2; }
    return area;
}

/* edges: 4 ints each (corner a, corner b, piece left, piece right); at[v]: place in x; in[v]: 1 inside, 0 on the rim */
void areas(int n, int ne, const int *E, const int *at, const int *in, int size, const double *x, double r, double *A, double *G) {
    double dx[256], dy[256], L[256];
    #define X(v) (in[v] ? x[at[v]] : cos(x[at[v]]))
    #define Y(v) (in[v] ? x[at[v] + 1] : sin(x[at[v]]))
    for (int e = 0; e < ne; e++) { int a = E[4*e], b = E[4*e+1];
        double p = X(b) - X(a), q = Y(b) - Y(a); L[e] = sqrt(p * p + q * q); if (L[e] == 0) L[e] = 1e-12; dx[e] = p / L[e]; dy[e] = q / L[e]; }
    memset(G, 0, sizeof(double) * n * size);
    for (int c = 0; c < n; c++) {
        Line l[M]; int id[M], sg[M], vis[M], m = 0; double lo[M], hi[M];
        for (int e = 0; e < ne; e++) for (int s = 0; s < 2; s++) if (E[4*e+2+s] == c) {
            int sign = s ? -1 : 1; double ux = dx[e] * sign, uy = dy[e] * sign; int a = E[4*e];
            l[m].px = X(a) - r * uy; l[m].py = Y(a) + r * ux; l[m].ux = ux; l[m].uy = uy; id[m] = e; sg[m++] = sign; }
        A[c] = region(l, m, 1 - r, lo, hi, vis);
        for (int i = 0; i < m; i++) if (vis[i]) {
            int e = id[i]; double a = lo[i], z = hi[i]; if (sg[i] < 0) { double t = a; a = -z; z = -t; }
            double tb = (z * z - a * a) / 2 / L[e], ta = (z - a) - tb, nx = l[i].uy, ny = -l[i].ux;
            for (int w = 0; w < 2; w++) { int v = E[4*e+w]; double t = w ? tb : ta;
                if (in[v]) { G[c*size+at[v]] += nx * t; G[c*size+at[v]+1] += ny * t; }
                else G[c*size+at[v]] += t * (-nx * sin(x[at[v]]) + ny * cos(x[at[v]])); } }
    }
}

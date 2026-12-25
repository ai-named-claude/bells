// Every magic square of order 5 (known: 275,305,224 up to turning and mirroring), counted by where its odd numbers stand.
//   g++ -O3 -march=native -std=c++20 -pthread all5.cpp -o all5 && ./all5 THREADS OUT     OUT: lines "pattern count", pattern = 25 cells row by row, # odd
// Only centres 1 to 13 are searched: v -> 26 - v keeps odd odd and turns centre c into 26 - c.
#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <thread>
#include <vector>
using u = uint32_t; static const int S = 65;
static std::vector<std::atomic<u>> *hist; static std::atomic<int> job{0}; static std::atomic<long> total{0};
#define EACH(v, set) for (u _##v = (set); _##v; _##v &= _##v - 1) if (int v = __builtin_ctz(_##v); true)
static inline bool ok(int v, u fr) { return v > 0 && v < 26 && (fr >> v & 1); }
static void work() {
    const u ALL = ((1u << 26) - 1) & ~1u; long mine = 0;
    for (int j; (j = job++) < 13 * 25;) {
        int c = j / 25 + 1, A = j % 25 + 1; if (A == c) continue; int w = c == 13 ? 1 : 2; u f0 = ALL & ~(1u << c) & ~(1u << A);
        EACH(D, f0) { if (D < A) continue; u f1 = f0 & ~(1u << D);
        EACH(p, f1) { int q = S - A - D - c - p; u f2 = f1 & ~(1u << p); if (!ok(q, f2)) continue; f2 &= ~(1u << q);          // a11 = p, a33 = q
        EACH(B, f2) { if (B < A) continue; u f3 = f2 & ~(1u << B);
        EACH(C, f3) { if (C < B) continue; u f4 = f3 & ~(1u << C);
        EACH(r, f4) { int s = S - B - C - c - r; u f5 = f4 & ~(1u << r); if (!ok(s, f5)) continue; f5 &= ~(1u << s);          // a13 = r, a31 = s
            const u base = (A & 1) | (B & 1) << 4 | (p & 1) << 6 | (r & 1) << 8 | (c & 1) << 12 | (s & 1) << 16 | (q & 1) << 18 | (C & 1) << 20 | (D & 1) << 24;
            EACH(a01, f5) { u f6 = f5 & ~(1u << a01);
            EACH(a03, f6) { int a02 = S - A - B - a01 - a03; u f7 = f6 & ~(1u << a03); if (!ok(a02, f7)) continue; f7 &= ~(1u << a02);
            EACH(a41, f7) { int a21 = S - a01 - p - s - a41; u f8 = f7 & ~(1u << a41); if (!ok(a21, f8)) continue; f8 &= ~(1u << a21);
            EACH(a43, f8) { int a42 = S - C - D - a41 - a43; u f9 = f8 & ~(1u << a43); if (!ok(a42, f9)) continue; f9 &= ~(1u << a42);
                int a23 = S - a03 - r - q - a43; if (!ok(a23, f9)) continue; f9 &= ~(1u << a23);
                const int two = S - a21 - c - a23, mid = S - a02 - c - a42;                                                      // a20 + a24, a12 + a32
                EACH(a12, f9) { int a32 = mid - a12; u g = f9 & ~(1u << a12); if (!ok(a32, g)) continue; g &= ~(1u << a32);
                EACH(a20, g) { int a24 = two - a20; u h = g & ~(1u << a20); if (!ok(a24, h)) continue; h &= ~(1u << a24);
                EACH(a10, h) { int a30 = S - A - C - a10 - a20; u i = h & ~(1u << a10); if (!ok(a30, i)) continue; i &= ~(1u << a30);
                    int a14 = S - a10 - p - a12 - r; if (!ok(a14, i)) continue; i &= ~(1u << a14);
                    int a34 = S - a30 - s - a32 - q; if (i != 1u << (a34 & 31) || a34 < 1 || a34 > 25 || B + a14 + a24 + a34 + D != S) continue;
                    mine += w;
                    u m = base | (a01 & 1) << 1 | (a02 & 1) << 2 | (a03 & 1) << 3 | (a10 & 1) << 5 | (a12 & 1) << 7 | (a14 & 1) << 9 | (a20 & 1) << 10 | (a21 & 1) << 11 | (a23 & 1) << 13
                        | (a24 & 1) << 14 | (a30 & 1) << 15 | (a32 & 1) << 17 | (a34 & 1) << 19 | (a41 & 1) << 21 | (a42 & 1) << 22 | (a43 & 1) << 23;
                    (*hist)[m].fetch_add(w, std::memory_order_relaxed);
                } } } } } } } } } } } }
        if (A % 5 == 0) fprintf(stderr, "%d/%d ", j, 13 * 25);
    }
    total += mine;
}
int main(int n, char** a) {
    if (n < 3) return 1;
    hist = new std::vector<std::atomic<u>>(1 << 25); std::vector<std::thread> t; for (int i = 0; i < atoi(a[1]); i++) t.emplace_back(work); for (auto& x : t) x.join();
    FILE* f = fopen(a[2], "w"); long kinds = 0, sum = 0;
    for (u m = 0; m < 1u << 25; m++) if (u k = (*hist)[m]) { kinds++; sum += k; char s[26] = {}; for (int i = 0; i < 25; i++) s[i] = m >> i & 1 ? '#' : '.'; fprintf(f, "%s %u\n", s, k); }
    fclose(f); printf("\nsquares %ld  sum over patterns %ld  patterns as met %ld\n", total.load(), sum, kinds);
}

/* Bộ dựng hình món ăn nhìn từ trên xuống. Mỗi món là một bản đồ độ cao kèm màu, độ nhám và độ trong;
   ánh sáng được tính bằng cách bắn tia trên bản đồ đó (đèn softbox, bóng mềm, phản chiếu, tán xạ dưới bề mặt).
   Chỉ dùng thư viện chuẩn C++. Không dùng ảnh, model 3D hay texture bên ngoài. */
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <thread>
#include <vector>
#include "jpeg.h"

struct V { float x, y, z; };
static inline V v3(float a, float b, float c) { return {a, b, c}; }
static inline V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
static inline V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static inline V operator*(V a, float k) { return {a.x * k, a.y * k, a.z * k}; }
static inline V operator*(V a, V b) { return {a.x * b.x, a.y * b.y, a.z * b.z}; }
static inline float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline V norm(V a) { return a * (1.f / sqrtf(dot(a, a) + 1e-12f)); }
static inline V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
static inline float cl(float x, float a = 0, float b = 1) { return x < a ? a : x > b ? b : x; }
static inline float ss(float a, float b, float x) { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }
static inline float mixf(float a, float b, float t) { return a + (b - a) * t; }
static inline V mix(V a, V b, float t) { t = cl(t); return a * (1 - t) + b * t; }
static inline float lin(float c) { return c <= .04045f ? c / 12.92f : powf((c + .055f) / 1.055f, 2.4f); }
static inline V hex(uint32_t h) { return {lin(((h >> 16) & 255) / 255.f), lin(((h >> 8) & 255) / 255.f), lin((h & 255) / 255.f)}; }
static inline float hash(int x, int y, int s = 0) { uint32_t h = x * 374761393u + y * 668265263u + s * 2246822519u; h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16; return (h & 0xffffff) / 16777216.f; }
static float noise(float x, float y, int s = 0) {
  int i = (int)floorf(x), j = (int)floorf(y); float u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
  return mixf(mixf(hash(i, j, s), hash(i + 1, j, s), u), mixf(hash(i, j + 1, s), hash(i + 1, j + 1, s), u), v);
}
static float fbm(float x, float y, int s = 0, int o = 4) { float a = .5f, r = 0, n = 0; for (int i = 0; i < o; i++) { r += a * noise(x, y, s + i * 17); n += a; a *= .5f; x = x * 2.03f + 7.1f; y = y * 2.03f + 3.7f; } return r / n; }
/* Khoảng cách tới điểm gần nhất và mã của điểm đó */
static float cells(float x, float y, int s, float &id) { int i = (int)floorf(x), j = (int)floorf(y); float b = 9; for (int a = -1; a < 2; a++) for (int c = -1; c < 2; c++) { float px = i + a + hash(i + a, j + c, s), py = j + c + hash(i + a, j + c, s + 9), d = hypotf(px - x, py - y); if (d < b) { b = d; id = hash(i + a, j + c, s + 5); } } return b; }

static const int N = 1200, OUT = 600;
static const float SPAN = 1.03f; /* đĩa bán kính 1 nằm gọn trong khung vuông */
struct Px { float h; V c; float rough, sss, f0; };
static std::vector<Px> G;
static float FS = 1.2f; /* phóng món so với đĩa */
static float FR = 0; /* xoay cả món trên đĩa */
static void place(float &x, float &y) { float c = cosf(FR), s = sinf(FR), a = x * FS, b = y * FS; x = a * c - b * s; y = a * s + b * c; }
static float coord(int i) { return (i + .5f) / N * 2 * SPAN - SPAN; }
struct Hit { float h; V c; float rough = .4f, sss = 0, f0 = .04f; };
static const float NO = -9;

template <class F> static void rows(int a, int b, F f) {
  int T = std::max(1u, std::thread::hardware_concurrency()); std::vector<std::thread> t;
  for (int k = 0; k < T; k++) t.emplace_back([=] { for (int y = a + k; y < b; y += T) f(y); });
  for (auto &x : t) x.join();
}
/* Đặt một vật tại (cx, cy), xoay ang, bán kính bao R, nằm ở độ cao z0. f(u, v) trả về bề mặt trong tọa độ riêng của vật */
template <class F> static void obj(float cx, float cy, float ang, float R, float z0, F f) {
  place(cx, cy); ang += FR; R *= FS;
  float ca = cosf(ang), sa = sinf(ang); auto ix = [](float x) { return (int)((x + SPAN) / (2 * SPAN) * N); };
  int x0 = std::max(0, ix(cx - R)), x1 = std::min(N, ix(cx + R) + 1), y0 = std::max(0, ix(cy - R)), y1 = std::min(N, ix(cy + R) + 1);
  for (int j = y0; j < y1; j++) for (int i = x0; i < x1; i++) {
    float x = coord(i) - cx, y = coord(j) - cy; Hit q = f((x * ca + y * sa) / FS, (-x * sa + y * ca) / FS); if (q.h <= NO + 1) continue;
    Px &p = G[j * N + i]; float h = (q.h + z0) * FS; if (h > p.h) p = {h, q.c, q.rough, q.sss, q.f0};
  }
}
/* Độ cao đang có tại một điểm, để đặt vật chồng lên */
static float top(float x, float y) { place(x, y); int i = cl((x + SPAN) / (2 * SPAN), 0, .999f) * N, j = cl((y + SPAN) / (2 * SPAN), 0, .999f) * N; return G[j * N + i].h / FS; }
/* Nước sốt, dầu: phủ màu và làm bóng lớp đang có, không đổi hình */
template <class F> static void coat(F f) { rows(0, N, [&](int j) { for (int i = 0; i < N; i++) { Px &p = G[j * N + i]; f(coord(i), coord(j), p); } }); }

static void plate(uint32_t deep = 0x0D3029, uint32_t lit = 0x205546) {
  FS = 1.2f; FR = 0;
  G.assign(N * N, Px{0, v3(0, 0, 0), .5f, 0, .04f});
  rows(0, N, [&](int j) { for (int i = 0; i < N; i++) {
    float x = coord(i), y = coord(j), r = hypotf(x, y), a = atan2f(y, x); Px &p = G[j * N + i];
    float well = ss(.66f, .8f, r), rim = ss(.8f, .985f, r);
    p.h = .015f + well * .055f + rim * .045f - ss(.985f, 1.0f, r) * .06f + .0016f * fbm(x * 9, y * 9, 3);
    float flow = fbm(a * 7 + 20, r * 3.2f, 11), cloud = fbm(x * 3 + 5, y * 3, 5), id, spot = cells(x * 34, y * 34, 7, id);
    V c = mix(hex(deep), hex(lit), .16f + .5f * well * flow + .28f * cloud * cloud + .22f * ss(.62f, .7f, r) * (1 - ss(.7f, .78f, r)));
    if (id > .93f) c = mix(c, hex(0x0A2620), .55f * (1 - ss(.08f, .2f, spot)));
    p.c = c; p.rough = .16f + .05f * cloud; p.f0 = .05f;
    float g = ss(.948f, .954f, r + .003f * noise(a * 30, 1, 4)); if (g > 0) { p.c = mix(c, hex(0xC9A86A), g); p.rough = mixf(p.rough, .28f, g); p.f0 = mixf(.05f, .45f, g); }
  } });
}

/* ---- Ánh sáng ---- */
static const V KEY = norm(v3(-.62f, -.7f, .8f)), KU = norm(cross(KEY, v3(0, 0, 1))), KW = cross(KEY, KU);
static const float KA = .5f, KB = .36f; /* nửa cạnh softbox, theo tan */
static V sky(V d) { float t = cl(d.z), side = ss(.55f, .95f, dot(d, norm(v3(.85f, .25f, .42f)))); return v3(.50f, .54f, .56f) * (.35f + .5f * t) + v3(1.1f, 1.02f, .9f) * side; }
static const V KEYC = v3(9.4f, 8.9f, 8.0f);
static bool inKey(V d) { float k = dot(d, KEY); return k > 0 && fabsf(dot(d, KU) / k) < KA * .8f && fabsf(dot(d, KW) / k) < KB; }
static std::vector<float> HH; static float HMAX;
/* Đi theo tia trên bản đồ độ cao. Trả về chỉ số ô bị chạm hoặc -1 nếu tia thoát ra ngoài */
static int march(float x, float y, float z, V d, float jit) {
  const float u = 2 * SPAN / N; float st = 1.6f * u, t = st * (.6f + jit);
  for (int k = 0; k < 120; k++) {
    float pz = z + d.z * t; if (pz > HMAX) return -1;
    int i = (int)((x + d.x * t + SPAN) / u), j = (int)((y + d.y * t + SPAN) / u); if (i < 0 || j < 0 || i >= N || j >= N) return -1;
    float h = HH[j * N + i]; if (pz < h - .0008f && pz > h - .25f) return j * N + i;
    t += st; st *= 1.045f;
  }
  return -1;
}
static void blur(std::vector<V> &a, const std::vector<float> &m, float s) { /* mờ có trọng số: ánh sáng không lan sang vật không trong */
  int R = (int)(s * 2.5f); std::vector<float> w(R + 1); for (int i = 0; i <= R; i++) w[i] = expf(-i * i / (2 * s * s)); std::vector<V> b(N * N); std::vector<float> mb(N * N);
  rows(0, N, [&](int y) { for (int x = 0; x < N; x++) { V c{0, 0, 0}; float q = 0; for (int k = -R; k <= R; k++) { int i = cl(x + k, 0, N - 1); float g = w[abs(k)] * m[y * N + i]; c = c + a[y * N + i] * g; q += g; } b[y * N + x] = c; mb[y * N + x] = q; } });
  rows(0, N, [&](int y) { for (int x = 0; x < N; x++) { V c{0, 0, 0}; float q = 0; for (int k = -R; k <= R; k++) { int j = cl(y + k, 0, N - 1); c = c + b[j * N + x] * w[abs(k)]; q += mb[j * N + x] * w[abs(k)]; } a[y * N + x] = c * (1 / (q + 1e-6f)); } });
}
static std::vector<uint8_t> SHOT; /* ảnh RGB vừa dựng */
static void shoot(const std::string &file, float expo = .60f) {
  HH.resize(N * N); HMAX = 0; for (int i = 0; i < N * N; i++) { HH[i] = G[i].h; HMAX = std::max(HMAX, HH[i]); }
  std::vector<V> nor(N * N), E(N * N), E2(N * N), S(N * N); const float u = 2 * SPAN / N;
  rows(0, N, [&](int y) { for (int x = 0; x < N; x++) { int a = std::max(0, x - 1), b = std::min(N - 1, x + 1), c = std::max(0, y - 1), d = std::min(N - 1, y + 1); nor[y * N + x] = norm(v3((HH[y * N + a] - HH[y * N + b]) / ((b - a) * u), (HH[c * N + x] - HH[d * N + x]) / ((d - c) * u), 1)); } });
  for (int pass = 0; pass < 2; pass++) {
    const int A = pass ? 40 : 16, B = pass ? 28 : 8;
    rows(0, N, [&](int y) { for (int x = 0; x < N; x++) {
      int i = y * N + x; V n = nor[i], t = norm(cross(fabsf(n.x) < .7f ? v3(1, 0, 0) : v3(0, 1, 0), n)), b = cross(n, t), e{0, 0, 0}; float px = coord(x), py = coord(y), pz = HH[i] + .0012f, o = hash(x, y, 31), q = hash(x, y, 32);
      for (int k = 0; k < A; k++) { float r1 = (k + o) / A, r2 = fmodf(k * .61803f + q, 1), r = sqrtf(r1), f = 6.28318f * r2; V d = t * (r * cosf(f)) + b * (r * sinf(f)) + n * sqrtf(1 - r1);
        if (d.z < .02f) continue; int m = march(px, py, pz, d, hash(x, y, k)); if (m < 0) e = e + sky(d) * (1.f / A); else if (pass) e = e + G[m].c * E[m] * (1.f / A); }
      for (int k = 0; k < B; k++) { float a = ((k + o) / B * 2 - 1) * KA, c = (fmodf(k * .61803f + q, 1) * 2 - 1) * KB; V d = norm(KEY + KU * a + KW * c); float nl = dot(n, d); if (nl <= 0) continue; if (march(px, py, pz, d, hash(x, y, k + 50)) < 0) e = e + KEYC * (nl * .185f / B); }
      E2[i] = e; } });
    E = E2;
  }
  std::vector<float> m(N * N); for (int i = 0; i < N * N; i++) m[i] = G[i].sss + .001f;
  std::vector<V> b1 = E, b2 = E; blur(b1, m, 5); blur(b2, m, 15);
  rows(0, N, [&](int y) { for (int x = 0; x < N; x++) {
    int i = y * N + x; Px &g = G[i]; V n = nor[i], t = norm(cross(fabsf(n.x) < .7f ? v3(1, 0, 0) : v3(0, 1, 0), n)), b = cross(n, t), s{0, 0, 0}; const int K = 28; float al = std::max(.02f, g.rough * g.rough), o = hash(x, y, 71), q = hash(x, y, 72);
    for (int k = 0; k < K; k++) { float r1 = (k + o) / K, f = 6.28318f * fmodf(k * .61803f + q, 1), ct = sqrtf((1 - r1) / (1 + (al * al - 1) * r1)), st = sqrtf(std::max(0.f, 1 - ct * ct)); V hv = t * (st * cosf(f)) + b * (st * sinf(f)) + n * ct;
      V l = hv * (2 * hv.z) - v3(0, 0, 1); if (l.z < .02f || dot(l, n) <= 0) continue; V fr = mix(v3(g.f0, g.f0, g.f0), v3(1, 1, 1), powf(1 - cl(hv.z), 5)); if (g.f0 > .2f) fr = fr * mix(g.c, v3(1, 1, 1), .25f) * 1.7f;
      int h = march(coord(x), coord(y), HH[i] + .0012f, l, hash(x, y, k + 90)); V c = h >= 0 ? G[h].c * E[h] : inKey(l) ? KEYC : sky(l); s = s + c * fr * (1.f / K); }
    V e = E[i]; if (g.sss > .01f) { V z = v3(mixf(b1[i].x, b2[i].x, .75f), mixf(b1[i].y, b2[i].y, .4f), mixf(b1[i].z, b2[i].z, .2f)); e = mix(e, z, g.sss); }
    float metal = g.f0 > .2f ? .45f : 1; S[i] = g.c * e * metal + s; } });
  std::vector<uint8_t> o(OUT * OUT * 3); auto tone = [&](float c) { c *= 1.28f * expo; c = (c * (2.51f * c + .03f)) / (c * (2.43f * c + .59f) + .14f); c = cl(c); return (uint8_t)(255 * (c <= .0031308f ? c * 12.92f : 1.055f * powf(c, 1 / 2.4f) - .055f) + .5f); };
  for (int y = 0; y < OUT; y++) for (int x = 0; x < OUT; x++) { V c{0, 0, 0}; for (int k = 0; k < 4; k++) { V q = S[(2 * y + k / 2) * N + 2 * x + k % 2]; c = c + v3(std::min(q.x, 6.f), std::min(q.y, 6.f), std::min(q.z, 6.f)) * .25f; } uint8_t *p = &o[(y * OUT + x) * 3]; p[0] = tone(c.x); p[1] = tone(c.y); p[2] = tone(c.z); }
  SHOT = o; if (file.empty()) return;
  if (!jpeg::write(file.c_str(), o.data(), OUT, OUT, 80)) { perror(file.c_str()); exit(1); }
}

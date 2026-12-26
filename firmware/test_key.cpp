// Host test: g++ -std=c++17 test_key.cpp && ./a.out
#include "halo_key.h"
#include <cstdio>
#include <cstdlib>
#include <initializer_list>
static int fails = 0;
#define CHECK(c) do { if (!(c)) { fails++; printf("FAIL line %d: %s\n", __LINE__, #c); } } while (0)
static float curveAt(const float *c, float mm) { int i = mm / .2f; if (i > 14) i = 14; float f = mm / .2f - i; return c[i] + f * (c[i+1] - c[i]); }
static float noise() { return (rand() % 1000 / 500.f - 1) * 1.5f; }
struct Rig { const float *c; float offset, swing; int dir;
  float adc(float mm) { return offset + dir * swing * curveAt(c, mm) + noise(); } };
static void hold(HaloKey &k, Rig &r, float mm, int ms) { while (ms--) k.update(r.adc(mm)); }
static void move(HaloKey &k, Rig &r, float a, float b, int ms) { for (int i = 1; i <= ms; i++) k.update(r.adc(a + (b - a) * i / ms)); }

int main() {
  const float offs[] = {-1100, -600, 0, 310, 634};   // includes readings that cross 0 mT (2048) mid-press
  for (int dir : {1, -1}) for (float o : offs) for (float scale : {.85f, 1.f, 1.2f}) {
    const float *c = CURVE_HALO; float nom = NOMINAL_HALO;
    Rig r{c, 2048 + dir * o, nom * scale, dir}; HaloKey k(c, nom, dir); k.begin(r.offset);
    hold(k, r, 0, 500); CHECK(!k.down);
    for (int i = 0; i < 5; i++) { move(k, r, 0, 3.f, 40); hold(k, r, 3.f, 60); CHECK(k.down); move(k, r, 3.f, 0, 40); hold(k, r, 0, 60); CHECK(!k.down); }
    if (scale >= 1) for (float t : {.6f, 1.2f, 2.f, 2.6f}) { hold(k, r, t, 20); if (fabsf(k.mm - t) > .15f) printf("  want %.1f got %.2f\n", t, k.mm); CHECK(fabsf(k.mm - t) < .15f); }
    // rapid trigger: small lift releases, small push presses again
    move(k, r, 0, 2.2f, 30); CHECK(k.down); move(k, r, 2.2f, 1.7f, 10); CHECK(!k.down); move(k, r, 1.7f, 2.2f, 10); CHECK(k.down);
    move(k, r, 2.2f, 0, 30); CHECK(!k.down);
    // slow drift of 3 mT must not type anything
    for (int i = 0; i < 60000; i++) { r.offset += 56.f / 60000; k.update(r.adc(0)); if (k.down) { CHECK(!"drift press"); break; } }
    hold(k, r, 0, 3000); CHECK(k.mm < .3f);
    // a long hold must stay pressed
    move(k, r, 0, 3.f, 40); hold(k, r, 3.f, 20000); CHECK(k.down);
  }
  // a neighbour bouncing up and down (0.21 mm leak) must not press, release or re-trigger this key
  { Rig r{CURVE_HALO, 2400, NOMINAL_HALO, -1}; HaloKey k(CURVE_HALO, NOMINAL_HALO, -1); k.begin(r.offset);
    float leak = NOMINAL_HALO * .21f / 3.f; move(k, r, 0, 3.f, 40); hold(k, r, 3.f, 50); move(k, r, 3.f, 0, 40); hold(k, r, 0, 100);
    for (int held = 0; held < 2; held++) { if (held) { move(k, r, 0, 2.f, 40); hold(k, r, 2.f, 20); }
      for (int i = 0; i < 4000; i++) { float n = 1.4f - 1.4f * cosf(i * .03f); float raw = r.adc(held ? 2.f : 0) + leak * n / 3.f;
        k.update(k.withoutNeighbour(raw, n, .21f)); CHECK(k.down == !!held); if (held) CHECK(fabsf(k.mm - 2.f) < .1f); } } }
  // powered up with the key held: must recover after it is released
  { Rig r{CURVE_HALO, 2500, NOMINAL_HALO, 1}; HaloKey k(CURVE_HALO, NOMINAL_HALO); k.begin(r.adc(3.f));
    move(k, r, 3.f, 0, 40); hold(k, r, 0, 300); CHECK(!k.down); move(k, r, 0, 3.f, 40); hold(k, r, 3.f, 50); CHECK(k.down); }
  // simulated switch, 119 to -31 mT either way round, magnets 5% strong: never flagged as saturated; 180 mT is
  for (int s : {1, -1}) { HaloKey k(CURVE_HALO, NOMINAL_HALO, -s); for (float mT : {147.f, 119.f, 0.f, -31.f, -106.f}) { k.update(2048 + s * mT * 9.3f); CHECK(!k.saturated); }
    k.update(2048 + s * 180 * 9.3f); CHECK(k.saturated); }
  { HaloKey k(CURVE_HALO, NOMINAL_HALO); k.begin(4090); k.update(4090); CHECK(k.saturated); }
  printf(fails ? "%d FAILED\n" : "all passed\n", fails); return !!fails;
}

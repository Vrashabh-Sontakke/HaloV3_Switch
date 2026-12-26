// One analog key: self-calibrating position + rapid trigger. No hardware dependencies.
// Position is measured from a tracked rest value, never from an absolute voltage.
#pragma once
#include <math.h>
#include <stdint.h>

struct HaloKey {
  static constexpr float TRAVEL = 3.0f;           // mm
  // settings (mm)
  float actuate = 1.2f, rapid = 0.3f, top_dead = 0.15f;
  // calibration (ADC counts)
  float nominal, rest = 0, swing;                 // swing = |bottom - rest|
  int8_t dir;                                     // +1 / -1: which way the signal moves on press
  const float *curve;                             // normalised signal at 0, 0.2 .. 3.0 mm (16 points)
  // state
  float mm = 0, peak = 0; bool down = false, saturated = false;
  uint16_t still = 0; float anchor = 0;

  HaloKey(const float *c, float nominal_counts, int8_t direction = 1)
      : nominal(nominal_counts), swing(nominal_counts * 0.9f), dir(direction), curve(c) {}

  void begin(float raw) { rest = anchor = raw; }  // average of many samples, key released

  float toMm(float n) const {                     // invert the curve
    if (n <= 0) return 0;
    for (int i = 1; i < 16; i++)
      if (n < curve[i]) return 0.2f * (i - 1 + (n - curve[i-1]) / (curve[i] - curve[i-1]));
    return TRAVEL;
  }

  // Optional: remove the leak from one neighbouring key before calling update().
  // leak = false travel in mm when that key is fully pressed (about 0.01 at 17 mm spacing).
  float withoutNeighbour(float raw, float neighbourMm, float leak) const {
    return raw + dir * swing * (leak / TRAVEL) * (neighbourMm / TRAVEL);
  }

  bool update(float raw) {                        // call at a fixed rate, about 1 kHz
    saturated = raw < 410 || raw > 3686;          // beyond 176 mT, the DRV5055A4's linear range at 3.3 V (12-bit)
    float d = (raw - rest) * dir;
    if (d < 0) { rest += (raw - rest) * 0.05f; d = 0; }          // above rest: follow quickly
    if (d > swing && d < nominal * 1.6f) swing += (d - swing) * 0.1f; // learn a deeper bottom
    mm = toMm(d / swing);

    // slow rest tracking (temperature): only near the top, and only after 1 s without movement
    if (fabsf(raw - anchor) > nominal * 0.02f) { anchor = raw; still = 0; }
    else if (still < 1000) still++;
    if (still >= 1000 && mm < 0.4f) rest += (raw - rest) * 0.002f;

    if (!down) {
      if (mm < peak) peak = mm;                   // peak = highest stem point since release
      if (mm >= actuate && mm - peak >= rapid) { down = true; peak = mm; }
    } else {
      if (mm > peak) peak = mm;                   // peak = deepest point since press
      if (mm <= top_dead || peak - mm >= rapid) { down = false; peak = mm; }
    }
    return down;
  }
};

// From sim/model.py; replace with a measured curve once you have one.
static const float CURVE_HALO[16] = {0,.031f,.065f,.103f,.145f,.193f,.245f,.304f,.368f,.440f,.518f,.603f,.694f,.792f,.894f,1};
// DRV5055A4 at 3.3 V: 7.5 mV/mT, 12-bit ADC -> 9.3 counts/mT, 150.6 mT over the press (119 to -31)
static const float NOMINAL_HALO = 150.6f * 9.3f;

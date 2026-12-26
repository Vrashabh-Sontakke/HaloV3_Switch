// One analog key: self-calibrating position + rapid trigger. No hardware dependencies.
// Position is measured from a tracked rest value, never from an absolute voltage.
#pragma once
#include <math.h>
#include <stdint.h>

struct HaloKey {
  static constexpr float TRAVEL = 2.8f;           // mm
  // settings (mm)
  float actuate = 1.2f, rapid = 0.3f, top_dead = 0.15f;
  // calibration (ADC counts)
  float nominal, rest = 0, swing;                 // swing = |bottom - rest|
  int8_t dir;                                     // +1 / -1: which way the signal moves on press
  const float *curve;                             // normalised signal at 0, 0.2 .. 2.8 mm (15 points)
  // state
  float mm = 0, peak = 0; bool down = false, saturated = false;
  uint16_t still = 0; float anchor = 0;

  HaloKey(const float *c, float nominal_counts, int8_t direction = 1)
      : nominal(nominal_counts), swing(nominal_counts * 0.9f), dir(direction), curve(c) {}

  void begin(float raw) { rest = anchor = raw; }  // average of many samples, key released

  float toMm(float n) const {                     // invert the curve
    if (n <= 0) return 0;
    for (int i = 1; i < 15; i++)
      if (n < curve[i]) return 0.2f * (i - 1 + (n - curve[i-1]) / (curve[i] - curve[i-1]));
    return TRAVEL;
  }

  // Optional: remove the leak from one neighbouring key before calling update().
  // leak = false travel in mm when that key is fully pressed (0.040 at 17 mm spacing, 0.025 at 19.05 mm).
  float withoutNeighbour(float raw, float neighbourMm, float leak) const {
    return raw + dir * swing * (leak / TRAVEL) * (neighbourMm / TRAVEL);
  }

  bool update(float raw) {                        // call at a fixed rate, about 1 kHz
    saturated = raw < 125 || raw > 3970;          // closer than ~0.1 V to a rail (12-bit)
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
static const float CURVE_HALO[15] = {0,.043f,.097f,.160f,.233f,.313f,.399f,.488f,.577f,.665f,.748f,.825f,.893f,.952f,1};
// DRV5055A3 at 3.3 V: 15 mV/mT, 12-bit ADC -> 18.6 counts/mT, 34.7 mT over the press
static const float NOMINAL_HALO = 34.7f * 18.6f;

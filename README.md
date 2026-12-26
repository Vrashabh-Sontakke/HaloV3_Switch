# Halo V3 Switch

A silent, magnetically levitated switch in which **the top housing is one hollow post, and the stem slides in it on three small ribs and six nubs**. Two identical disc magnets push apart on the centre line, with a Hall sensor on a small round board between them. O-rings cushion both ends of the travel. **Simulated only: nothing has been printed or measured yet.**

![Section](docs/section.png)
![Parts](docs/parts.png)

| | |
|---|---|
| Travel | 2.8 mm |
| Force (N35 magnets) | 16 gf at the top, 29 gf halfway, 57 gf at the bottom, always rising; 13% off a straight line |
| Magnets | two discs, 6 x 1.5 mm, magnetised through the thickness; both fixed in place |
| O-rings | two, 9 mm inside diameter x 1 mm thick, soft silicone |
| Sensor | DRV5055A4 Hall sensor, SOT-23 |
| Height | 3.1 mm above the plate, 7.3 mm below it |
| Plate | 14 mm cutout, 1.2 mm thick, **not steel** (steel bends the field) |
| Keycaps | MX-stem low-profile caps (`stem_mx`) or Choc V1 caps (`stem_choc`) |
| Worst stem tilt | 1.1 degrees at the top, 0.75 at the bottom |
| Parts per switch | 3 printed, 2 magnets, 2 O-rings, 1 board, 3 wire pins; no screws |

## The guide

- **Only small peaks touch.** Six half-round nubs around the housing's top opening guide the stem's neck, and three ribs guide its lower end. Both have a 0.05 mm gap. Every round wall keeps 0.2 mm clear and is designed never to touch.
- **Housing = hollow post.** The nubs and the rib grooves are in the same printed part, so they stay in line with each other. The nubs are on the housing because the O-ring has to slide over the neck.
- **Stem = tube.** Its lower half slides down over a boss in the base, with a 0.2 mm gap. The boss is designed never to touch it.
- **Three half-round ribs** on the stem run in matching grooves in the housing. They keep the lower end centred and stop the stem turning. Each groove is a true half circle, 0.9 mm wide and 0.45 mm deep; the ribs follow it with an even gap. They are spaced slightly unevenly, so the stem fits only one way round. The ribs are 1.5 mm long, at the lower end of the stem. With the key up they already sit fully inside the close-fitting grooves, and the grooves widen and end 0.5 mm above them, so the tops of the ribs touch nothing. Above that the bore is plain and round, and 0.2 mm clear of the top O-ring. A small flare at the bottom of each groove guides the ribs in during assembly.
- **Friction.** Pressing 4 mm off centre adds roughly 19 to 31% to the force at a friction coefficient of 0.2, and half that with dry PTFE lubricant at 0.1.
- **Fit** matters more for wobble than any rib dimension. Print one housing with all four stems and use the tightest one that falls through under its own weight. The same sizes exist for `stem_choc`.

| Stem | Gap per side at nubs and ribs | Worst tilt at the top | Twist either way |
|---|---|---|---|
| `stem_mx_tight_0.02` | 0.03 mm | 0.7 degrees | 0.4 degrees |
| `stem_mx` | 0.05 mm | 1.1 degrees | 0.6 degrees |
| `stem_mx_shave_0.02` | 0.07 mm | more | more |
| `stem_mx_shave_0.04` | 0.09 mm | more | more |

## O-rings

Both are the same size. The housing has **no O-ring groove or cutout**: its ceiling is flat and the nubs in its top opening slope back at both ends, so nothing catches.

- **Top:** around the stem, on its step. It meets the flat ceiling.
- **Without the top O-ring:** print the stem from `stl/no_top_oring/` instead. A solid collar takes the ring's place, so travel, force and sensor readings stay the same, but the key clicks when it springs back up. Do not simply leave the ring out of a normal stem: it would rise 0.5 mm further and stop on its three small ribs.
- **Bottom:** on the floor of the base, around the boss. The end of the stem tube lands on it, so the sensor board never takes the impact.

If you cannot find the size, punch washers from 1 mm silicone sheet: 11 mm outside with a 9 mm hole. The thickness must be 1 mm, because it sets the travel.

## Sensor

The sensor hangs under its board, on the centre line. The magnets repel, so their fields partly cancel between them.

- The reading runs from 126 mT at rest to 34 mT when pressed. The **DRV5055A4** reads up to 176 mT. Do not fit the A3: it stops at 88 mT.
- The signal is about 12% off a straight line. The firmware corrects it with a curve.
- One fully pressed neighbour changes the reading by about 0.02 mm at 17 mm key spacing.
- The figures are for N35 magnets. Stronger grades raise both the force and the field, and could saturate the sensor.

![Curves](docs/curves.png)

## Changing the force later

The bottom magnet's position is fixed in the printed base. To change it, edit `gap` in `cad/halo.scad`, run `build.sh` and print a new `base` and `housing`. The switch gets deeper or shallower by the same amount. Keep `gap` at 3 mm or more so that the sensor clears the magnet.

| `gap` | Top / middle / bottom, gf | Sensor, mT | Depth |
|---|---|---|---|
| 3.2 | 18 / 32 / 63 | 141 to 49 | 7.1 mm |
| **3.4** | **16 / 29 / 57** | **126 to 34** | **7.3 mm** |
| 3.7 | 14 / 26 / 49 | 105 to 13 | 7.6 mm |
| 4.0 | 13 / 22 / 42 | 86 to -6 | 7.9 mm |

Only the 3.4 mm version has been through the fit check.

## Build one

1. Print `housing`, `base` and the four stem sizes in tough resin at 0.05 mm layers. Lightly sand the ribs and the neck, clear any resin from between the nubs, and add dry PTFE lubricant.
2. Glue a magnet up into the stem with a tiny drop. Stretch an O-ring over the top of the stem, down to the step.
3. Push the stem up into the housing from below, turning it until the three ribs find their grooves. The O-ring squeezes slightly on the way in.
4. Solder the sensor and capacitor to the underside of the board. Solder three 0.5 mm wires into the holes, trimmed almost flush on top (0.2 mm at most, or a hard press could touch them) and pointing down. Component leg offcuts work.
5. Drop the other magnet into the boss so that it **pushes the stem away**. The repulsion holds it down; no glue is needed. The hole underneath is for pushing it out again.
6. Feed the three pins through the boss until the board sits flat on it. It fits only one way. Fix the edge with a tiny drop of glue.
7. Put the second O-ring over the boss and push the base onto the housing until both tongues click.
8. Mark which way up the magnets go and build every switch the same.

## Wiring

![Sensor board](docs/sensor_board.png)

The pins come out underneath, marked `+` (3.3 V) and `-` (ground) on the base; the third is `S`, the signal. Solder wires to them, or solder the switch into a custom board with the `Halo_Main_Board` footprint. Run one `S` wire per key to an analog multiplexer such as the 74HC4067, then to an ADC pin.

`firmware/halo_key.h` handles calibration and rapid trigger; set `direction` to -1 if the reading falls when you press.

## Files

`cad/` source, `stl/` parts to print, `pcb/gerbers/` board files (0.6 mm thick), `sim/` force, field and fit checks, `firmware/` key logic and test. `build.sh` re-exports the STLs. `old_side_sensor/` is the earlier version with a side sensor and a screw-adjustable bottom magnet.

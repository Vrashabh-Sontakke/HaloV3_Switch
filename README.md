# Halo V3 Switch

A silent, magnetically levitated low-profile switch in which two identical disc magnets push apart on the centre axis. A Hall sensor sits between them, facing up, on a small round board just above the bottom magnet. O-rings cushion both ends of the travel. **Simulated only: nothing has been printed or measured yet.**

[![3D render: the parts come together, then the key is pressed](docs/halo_v3.webp)](docs/halo_v3.mp4)

*Computer render with a quarter cut away, not a photo. Click it for the video file.*

![The switch being pressed](docs/press.gif)
![Section](docs/section.png)
![Parts](docs/parts.png)

| | |
|---|---|
| Travel | 3.0 mm |
| Force (N35 magnets) | 23 gf at the top, 46 gf halfway, 102 gf at the bottom, always rising; 15% off a straight line |
| Magnets | two discs, 6 x 1.5 mm, magnetised through the thickness; both fixed in place |
| O-rings | two, 9 mm inside diameter x 1 mm thick, soft silicone; or none, with a stem from `stl/no_orings/` |
| Sensor | DRV5055A4 Hall sensor, SOT-23 |
| Height | 3.1 mm above the plate, 6.2 mm below it |
| Plate | 14 mm cutout, 1.2 mm thick, **not steel** (steel bends the field) |
| Keycaps | MX-stem low-profile caps (`stem_mx`) or Choc V1 caps (`stem_choc`) |
| Worst stem tilt | 1.5 degrees at the top, 0.85 at the bottom |
| Parts per switch | 3 printed, 2 magnets, 2 O-rings (or none), 1 board, 3 wire pins; no screws |

## The guide

- **Only small peaks touch.** Six half-round nubs around the housing's top opening guide the stem's neck, and three ribs guide its lower end. Both have a 0.05 mm gap. Every round wall keeps 0.2 mm clear and is designed never to touch.
- **Housing = hollow post.** The nubs and the rib grooves are in the same printed part, so they stay in line with each other. The nubs are on the housing because the O-ring has to slide over the neck.
- **Stem = tube.** Its lower half slides down over a boss in the base, with a 0.2 mm gap. The boss is designed never to touch it.
- **Three half-round ribs** on the stem run in matching grooves in the housing. They keep the lower end centred and stop the stem turning. Each groove is a true half circle, 0.9 mm wide and 0.45 mm deep; the ribs' round tips follow it with an even gap, and their sides run straight down to the stem for strength. They are spaced slightly unevenly, so the stem fits only one way round. The ribs are 1.5 mm long, at the lower end of the stem. With the key up they already sit fully inside the close-fitting grooves, and the grooves widen and end 0.5 mm above them, so the tops of the ribs touch nothing. Above that the bore is plain and round, and 0.2 mm clear of the top O-ring. A small flare at the bottom of each groove guides the ribs in during assembly.
- **Friction.** Pressing 4 mm off centre adds roughly 21 to 38% to the force at a friction coefficient of 0.2, and half that with dry PTFE lubricant at 0.1.
- **Fit** matters more for wobble than any rib dimension. Print one housing with all four stems and use the tightest one that falls through under its own weight. The same sizes exist for `stem_choc`.

| Stem | Gap per side at nubs and ribs | Worst tilt at the top | Twist either way |
|---|---|---|---|
| `stem_mx_tight_0.02` | 0.03 mm | 0.9 degrees | 0.4 degrees |
| `stem_mx` | 0.05 mm | 1.5 degrees | 0.6 degrees |
| `stem_mx_shave_0.02` | 0.07 mm | more | more |
| `stem_mx_shave_0.04` | 0.09 mm | more | more |

## O-rings

Both are the same size. The housing has **no O-ring groove or cutout**: its ceiling is flat and the nubs in its top opening slope back at both ends, so nothing catches.

- **Top:** around the stem, on its step. It meets the flat ceiling.
- **Bottom:** on the floor of the base, around the boss. The end of the stem tube lands on it, so the sensor board never takes the impact.

**Without O-rings:** print the stem from `stl/no_orings/` instead and leave **both** rings out. Everything else is the same part. A solid collar replaces the top ring and a 1 mm longer tube replaces the bottom one, so travel, force, height and sensor readings stay the same, but the key clicks at both ends.

Do not mix the two: a normal stem without its bottom ring drops 1 mm too far and its magnet hits the sensor, and a `no_orings` stem does not fit with rings in place.

If you cannot find the size, punch washers from 1 mm silicone sheet: 11 mm outside with a 9 mm hole. The thickness must be 1 mm, because it sets the travel.

## Sensor

The sensor sits on top of its board, on the centre line, facing the stem magnet. The magnets repel, so their fields partly cancel between them.

- The reading runs from +119 mT at rest, through zero, to -31 mT when pressed. That is normal: the sensor reads both directions, and the signal never turns back, not even when a hard press squashes the O-ring.
- **Saturation.** The **DRV5055A4** reads up to 176 mT either way. The worst case is 147 mT, with magnets 5% too strong and every position slightly off. Do not fit the A3: it stops at 88 mT.
- **The sensor must face up.** Under the board it would sit too close to the bottom magnet and see 195 mT.
- With the stem taken out, the bottom magnet alone gives about 167 mT, so a reading near the limit is normal then.
- The signal is about 10% off a straight line. The firmware corrects it with a curve.
- One fully pressed neighbour changes the reading by about 0.01 mm at 17 mm key spacing.
- The figures are for N35 magnets. N52 would still not saturate the sensor (144 mT) but would raise the force by nearly half.

**Heat.** Repelling magnets this close weaken each other when hot. By a cautious estimate, plain N35 could lose some strength for good if a key is held down above about 40 C, or left unpressed above about 55 C, as in a parked car. N35H magnets avoid this.

![Curves](docs/curves.png)

## Changing the force later

The bottom magnet's position is fixed in the printed base. To change it, edit `gap` in `cad/halo.scad`, run `build.sh` and print a new `base` and `housing`. The switch gets deeper or shallower by the same amount. Do not go below 2.3 mm: the stem magnet could then hit the sensor on a hard press.

| `gap` | Top / middle / bottom, gf | Sensor, mT | Depth |
|---|---|---|---|
| **2.3** | **23 / 46 / 102** | **119 to -31** | **6.2 mm** |
| 2.6 | 21 / 40 / 86 | 125 to -8 | 6.5 mm |
| 3.0 | 18 / 33 / 70 | 132 to 22 | 6.9 mm |
| 3.4 | 15 / 28 / 57 | 137 to 47 | 7.3 mm |

Only the 2.3 mm version has been through the fit check.

## Build one

1. Print `housing`, `base` and the four stem sizes in tough resin at 0.05 mm layers. Lightly sand the ribs and the neck, clear any resin from between the nubs, and add dry PTFE lubricant.
2. Glue a magnet up into the stem with a tiny drop. Stretch an O-ring over the top of the stem, down to the step (skip the ring with a `no_orings` stem).
3. Push the stem up into the housing from below, turning it until the three ribs find their grooves. The O-ring has 0.2 mm of room and should not drag.
4. Solder the sensor and capacitor to the top of the board, the side with the markings. Solder three stiff 0.5 to 0.6 mm wires into the holes, pointing down, about 14 mm long and trimmed to 0.5 mm or less on top. Component leg offcuts work. Keep the solder underneath nearly flat, so the board lies flat on the boss.
5. Drop the other magnet into the boss so that it **pushes the stem away**. The repulsion holds it down; no glue is needed. The hole underneath is for pushing it out again.
6. Feed the three pins through the boss, sensor facing up, until the board sits flat on it. It fits only one way. Fix the edge with a tiny drop of glue.
7. Put the second O-ring over the boss (skip it with a `no_orings` stem) and push the base onto the housing until both tongues click.
8. Mark which way up the magnets go and build every switch the same.

## Wiring

![Sensor board](docs/sensor_board.png)

![Pins and connector](docs/pins.png)

The three pins come out side by side, **2.54 mm apart**, to suit the black connectors on jumper wires. The order is `S` (signal), `+` (3.3 V) and `-` (ground). `+` is always the middle pin, and a `-` on the base marks the ground side. With `+` in the middle, a connector plugged in backwards does not put power on the signal pin.

- **Bent flat (thinnest):** once the base is on, bend the pins under the switch, towards the middle, and push on one 3-way connector. It lies flat and reaches about 8.8 mm below the top of the plate. Keep the bare pins from touching each other.
- **Straight down:** three single connectors fit side by side, but they reach about 20 mm below the plate.
- The middle pin sits 0.9 mm further out, because the bottom magnet is in the way. Bending the pins flat hides that. Bend them before plugging in a 3-way connector.
- Thin wire can be loose in these connectors. If one slips off, use 0.6 mm wire, or solder.

You can also solder wires straight to the pins, or solder the switch into a custom board with the `Halo_Main_Board` footprint. Run one `S` wire per key to an analog multiplexer such as the 74HC4067, then to an ADC pin.

`firmware/halo_key.h` handles calibration and rapid trigger; set `direction` to -1 if the reading falls when you press.

## Files

`cad/` source, `stl/` parts to print (`stl/no_orings/`: stems for use without O-rings), `pcb/gerbers/` board files (0.6 mm thick), `sim/` force, field and fit checks and the animations (`sim/video/`: the 3D render), `firmware/` key logic and test. `build.sh` re-exports the STLs. `old_side_sensor/` is the earlier version with a side sensor and a screw-adjustable bottom magnet.

## Licence

Copyright 2026 Vrashabh-Sontakke. Everything in this repository is licensed under the [CERN Open Hardware Licence Version 2 - Strongly Reciprocal](LICENSE) (CERN-OHL-S-2.0). In short: you may build, change, share and sell it, but if you share a changed version, or products made from it, you must make your design files available under the same licence. The licence text is what counts, and it comes with no warranty.

Source location: https://github.com/Vrashabh-Sontakke/HaloV3_Switch

## Credits

Inspired by [MagLev Switch MX](https://github.com/famichu/MagLev_Switch_MX) by famichu. Halo V3 is a separate design and contains none of its files.

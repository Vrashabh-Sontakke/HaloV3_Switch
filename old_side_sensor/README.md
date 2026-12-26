# Halo V3 Switch

A thin, silent, magnetically levitated switch in which **the top housing is one hollow post that guides a round stem**. Two identical disc magnets push apart on the centre line. O-rings cushion both ends of the travel. **Simulated only: nothing has been printed or measured yet.**

![Section](docs/section.png)
![Parts](docs/parts.png)

| | |
|---|---|
| Travel | 2.8 mm |
| Force (N35 magnets) | 16 gf at the top, 29 gf halfway, 57 gf at the bottom, always rising |
| Magnets | two discs, 6 x 1.5 mm, magnetised through the thickness |
| Height | 3.1 mm above the plate, 7.3 mm below it with the plug flush |
| Plate | 14 mm cutout, 1.2 mm thick, **not steel** (steel bends the field) |
| Keycaps | MX-stem low-profile caps (`stem_mx`) or Choc V1 caps (`stem_choc`) |
| Worst stem tilt | 0.9 degrees at the top, 0.6 at the bottom |
| Parts per switch | 4 printed, 2 magnets, 2 O-rings, 1 board; no screws |

## The guide

- **Housing = hollow post.** The stem touches it at the top opening and in the lower half of the bore, with a 0.05 mm gap. Both surfaces are in the same printed part, so they stay in line with each other.
- **Stem = tube.** Its lower half slides down over a boss in the base. The boss holds the bottom magnet and is designed never to touch the stem (0.25 mm gap), so a small error in how the base sits does not cause rubbing.
- **Two keys** on the stem run in slots in the housing and stop it turning. The play is about 0.7 degrees. The slots are open only at the bottom.
- **Friction.** Pressing 4 mm off centre adds roughly 17 to 24% to the force at a friction coefficient of 0.2, and half that with dry PTFE lubricant at 0.1.
- **Fit.** Print one housing with `stem_mx`, `stem_mx_shave_0.02` and `stem_mx_shave_0.04`, and use the tightest one that falls through under its own weight. The same sizes exist for `stem_choc`.

## O-rings

The housing has **no O-ring groove or cutout**. Its ceiling is flat and its top opening is a plain round hole with softened edges.

| Ring | Inside diameter x thickness | Where it sits |
|---|---|---|
| Top | 8 x 1 mm | around the stem, on its step; meets the flat ceiling |
| Bottom | 6 x 1 mm | on the flat top of the boss, around a low pip; meets the inside of the stem |

Use soft silicone. If you cannot find these sizes, punch washers from 1 mm silicone sheet: 10 mm outside with an 8 mm hole, and 8 mm outside with a 6 mm hole. The rings must be 1 mm thick, because they set the travel.

## Changing the force

The bottom magnet sits in a screw-in plug. Turn it from below with a flat screwdriver, up to 1 mm either way from flush. One full turn is 0.8 mm; the eight marks are 0.1 mm apart. The bottom O-ring rests on the boss, not on the magnet, so the travel does not change.

Top / middle / bottom force in gf:

| Bottom magnet | Part | 1 mm in | 0.5 mm in | Flush | 0.5 mm out | 1 mm out |
|---|---|---|---|---|---|---|
| 6 x 1.5 | `plug` | 25 / 46 / 96 | 20 / 37 / 73 | **16 / 29 / 57** | 13 / 23 / 44 | 11 / 19 / 35 |
| 6 x 2 | `plug_2mm` | 30 / 56 / 115 | 24 / 44 / 88 | 20 / 35 / 68 | 16 / 29 / 53 | 14 / 23 / 42 |
| 6 x 3 | `plug_3mm` | 38 / 70 / 140 | 31 / 56 / 108 | 25 / 45 / 85 | 21 / 36 / 67 | 18 / 30 / 53 |

For `plug_2mm` and `plug_3mm`, "flush" means the magnet's top is at the same height as with `plug`; the plug itself sticks out 0.5 or 1.5 mm below the switch. Recalibrate the key after each change. A wrap of PTFE tape stops the plug turning on its own.

## Compared with V2

| | V2, two posts | V3, hollow post |
|---|---|---|
| Force, top / middle / bottom | 24 / 37 / 58 gf | 16 / 29 / 57 gf |
| Off a straight line | 6% | 13% |
| Worst tilt, top / bottom | 0.8 / 0.7 degrees | 0.9 / 0.6 degrees |
| Depth below the plate | 6.9 mm | 7.3 mm |
| Force adjustment | out only | in and out |
| Dampers | flat silicone | O-rings |

The force is less straight because the boss has to fit inside the stem, which limits the bottom magnet to 6 mm. V2's 10 mm magnet is what makes its force straighter.

## Sensor

A DRV5055A3 Hall sensor stands in one corner and reads the sideways part of the stem magnet's field. The reading runs from 27 to -8 mT, within 4.5% of a straight line, and the sensor's range is about 88 mT either way. Crossing zero is harmless: the output sits at half the supply there and keeps moving the same way.

One fully pressed neighbour changes the reading by at most 0.04 mm at 17 mm key spacing. Point the sensor corner the same way on every key.

![Curves](docs/curves.png)

## Build one

1. Print `housing`, `base`, `plug` and the three stem sizes in tough resin at 0.05 mm layers. Lightly sand the stem and add dry PTFE lubricant.
2. Glue a magnet up into the stem with a tiny drop. Stretch the 8 mm O-ring over the top of the stem, down to the step.
3. Push the stem up into the housing from below, keys in the two slots.
4. Solder the sensor, capacitor and wires to the board. Slide it up into the corner slot, sensor facing the stem.
5. Press the 6 mm O-ring over the pip on the boss, then push the base on until both tongues click.
6. Put the other magnet in the plug so that it **pushes the stem away**, and screw it in from below until flush.
7. Mark which way up the magnets go and build every switch the same.

## Wiring

![Sensor board](docs/sensor_board.png)

`+` is 3.3 V, `-` is ground, `S` is the signal. Chain `+` and `-`; run one `S` wire per key to an analog multiplexer such as the 74HC4067, then to an ADC pin. For a custom board, `Halo_Main_Board` has three pads that the sensor board solders to at a right angle. Cut an 8 mm hole under the switch to reach the plug.

This board is 0.6 mm longer and 0.2 mm narrower than V2's, so the two are not interchangeable. `firmware/halo_key.h` handles calibration and rapid trigger; set `direction` to -1 if the reading falls when you press.

## Files

`cad/` source, `stl/` parts to print, `pcb/gerbers/` board files (0.6 mm thick), `sim/` force, field and fit checks, `firmware/` key logic and test. `build.sh` re-exports the STLs.

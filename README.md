# Star Destroyer 1/2700 - Nano ESP32 fibre-optic lighting

Fibre-optic lighting for the Revell/Zvezda 1/2700 Imperial Star Destroyer, controlled by an
Arduino Nano ESP32. There is no app or switch: plug in the USB-C charger and the show starts,
unplug it and everything goes off.

19 independently-driven channels (7 engines, 10 hull sections, bridge and hangar bay) through three TBD62083APG 8-channel driver chips, built on two 5 x 7 cm prototype boards that fit inside the hull. Every channel plugs in
with a 2-pin JST XH connector, so LEDs can be swapped on and off for testing.
Power comes from a single USB-C charger via a USB-C Power Delivery breakout board, with only two
power wires (+5V and GND, plus the display base's trigger wire) running up through the model's display-stand support pole - including to the
Nano itself, powered through its own USB-C port rather than its VIN pin (VIN needs 6-21V; this
design's shared bus is 5V).

## Two phases, two folders

This repo is split into the two stages of actually building this: prove it works, then build it
for real.

### `testing/` - prove it on a breadboard first

Do this before you solder anything. Wire the whole circuit (all three driver boards, plus the
Nano itself, plugged straight into a breadboard like a chip would) exactly as drawn, upload the
pin-tester sketch, and confirm every channel lights correctly and the engines fade individually.
Any design mistake should surface here, where it costs nothing to fix.

- **`breadboard_test_diagrams.pdf`** - full wiring diagrams for the breadboard prototype, plus the
  short test procedure that goes with them.
- **`pin_test_nano.ino`** - lights every channel in turn (it still includes the unused accent
  channel, D9), then checks the engine PWM fades.
- **`engine_test_nano/engine_test_nano.ino`** - engines only (Board 1 alone): one at a time, all
  together, a fade on each, then the main sketch's spool-up, breathing and shimmer for 30 seconds.
- **`bridge_soak_nano/bridge_soak_nano.ino`** - holds the engines and bridge fully on (no PWM)
  and adds the hull zones after 6 minutes, logging the bridge pin's level to the Serial Monitor.
  It was used to track down the bridge drop-out described under Status.

### `build/` - the permanent build

Once the breadboard proves the design, this is the actual build: soldering the final two
prototype boards, wiring them into the hull, fitting the fibre optics, and powering it all up for
good. `pin_test_nano.ino` from `testing/` gets used again partway through, to re-check the
soldered boards - at that point it's only catching soldering mistakes, since the design itself
was already proven.

> **The PDFs below describe the earlier version of the sketch**, which had Bluetooth control,
> engine presets and accent lights. The wiring, boards and fibre work are unchanged; where a PDF
> talks about the app, presets or accent lights, this README and `main_nano_esp32.ino` win.

- **`build_guide.pdf`** - the full build guide: parts list, board wiring, the two-board layout,
  bench-testing the soldered boards, Bluetooth pairing, fibre-optic installation, final assembly
  and power-up, plus troubleshooting.
- **`perfboard_build_stages.pdf`** - the soldered boards in short sessions, each with its own
  tests: drawings of both boards (component side and underside), wire tables, how each
  channel's LEDs plug in, and the accent-light junction boards. Hole names: columns A-X, rows
  1-18 from the bottom.
- **`board_zone_map.pdf`** - one-page map of both boards showing which socket lights which part
  of the ship (Top, Trench, Under on each side, Bridge, Main and Aux engines, Hangar; the Accent
  socket is no longer used).
  Also the last page of `build_guide.pdf`.
- **`main_sketch_explained.pdf`** - a plain-language, worked-example walkthrough of the maths
  behind the engine spool-up, breathing, shimmer and gamma correction (its Bluetooth and preset
  sections no longer apply).
- **`engine_presets.pdf`** - the four old engine presets. The sketch now always uses the old
  "High" look (`ENG_BASE` etc. near the top of the sketch).
- **`main_nano_esp32.ino`** - the main sketch (all 19 channels, engine PWM, and the D0 trigger for
  the display base).

### `display_base/` - the acrylic display base

The black acrylic stand the model sits on: a small screen behind a smoked-acrylic wedge that plays
an opening sequence (logo, ship card, a receding text crawl and credits) with music whenever the
light show starts. A Raspberry Pi Zero 2 W with a Pimoroni Display HAT Mini and Audio Amp SHIM
runs it. Start with **`display_base/docs/display_build_guide.pdf`**; `display_base/README.md` maps
the folder.

- **`docs/`** - the build guide (parts, wiring, eight staged builds with checks), the acrylic
  assembly guide (exploded views) and the rev C acrylic drawings.
- **`base_cut_files/`** - rev C SVG/DXF laser-cut files, sheet previews and `JOB_SPEC.txt` for the
  fabricator.
- **`pi/`** - everything that goes on the Pi: `show.py`, `config.toml`, `crawl.txt`, `install.sh`,
  `starshow.service`. Your own logo and music go in `pi/assets/` (none included).
- **`nano/display_trigger_snippet.ino`** - the four trigger additions, kept for reference. They are
  already applied to `build/main_nano_esp32.ino`.
- **`tools/`** - the scripts that regenerate the cut files, drawings, diagrams and guides.

**How it connects:** the HUSB238 USB-C board moves into a pocket in the base's rear wall and feeds
two fused 5 V branches (F1 to the lighting up the pole, F2 to the Pi). A third pole wire runs from
Nano **D0** through a 1 kΩ resistor to the Pi's **GPIO26** (pin 37). D0 goes HIGH at power-on,
so the sequence starts with the lights. The three
pole wires join at a JST-PH 3-pin plug so the model can be lifted off.

## Board layout and channel plan

- **Board 1** (Nano + Driver C): the 7 engine sockets along its bottom edge, plus a right-angle
  **Hangar** socket at T6 (+5 V) / T7 (OUT) for the hangar bay (Nano A2 -> Driver C input 8).
- **Board 2** (Drivers A and B) has its 12 sockets grouped by where the leads go. Mount it with
  column A toward the left side of the hull, column X toward the right and the row 1 edge toward
  the stern and the support pole:
  - left edge: Hull 1-5 (pins in column C)
  - right edge: Hull 6-10 (pins in column V)
  - stern edge: Bridge (upright header, plug from above, lock ramp toward the drivers so pin 1
    is on J3) and the unused Accent socket (right-angle) on row 3. The bridge is a 5-LED cluster: two LEDs for the
    bridge towers and three for the raised upper-hull section.
  - the driver block is centred: Driver A fitted turned round (notch down, pin 1 at J7), the
    ribbon box header upright between the drivers (L/M, pin 1 at M15 on the key side), Driver B notch up (O15).

### Which socket lights which zone

Left and right are the ship's own sides, looking from the stern towards the bow
(see `build/board_zone_map.pdf`).

| Board 2 left edge | Zone | Board 2 right edge | Zone |
|---|---|---|---|
| Hull 1 | Top L1 | Hull 6 | Top R1 |
| Hull 2 | Top L2 | Hull 7 | Top R2 |
| Hull 3 | Trench L1 | Hull 8 | Trench R1 |
| Hull 4 | Trench L2 | Hull 9 | Trench R2 |
| Hull 5 | Under L | Hull 10 | Under R |

Board 1: Engines 1-3 are the main engines (Main 1-3, right-hand end of the engine row) and
Engines 4-7 are the smaller engines (Aux 1-4); the Hangar socket feeds the underside hangar bay.
Every zone cluster (hull, bridge and hangar) has 5 LEDs, each with its own 330 ohm resistor:
67 fibre LEDs in all (50 hull, 5 bridge, 5 hangar, 7 engines).
The LEDs of a cluster are joined by a daisy chain of thin 30 AWG wire (one red wire linking the
resistor ends, one black wire linking the short legs, tube to tube), so the tubes can sit wherever
the fibres need them and no thick bundle of leads forms - see Stage 3 of the build guide. The hull zones light in a random order, so the sketch is unchanged.

## How the show runs

Power on and, about 35 seconds later, the whole ship is lit:

| Time after power-on | What happens |
|---|---|
| 0-11 s | engines spool up one after another (Main 1, Main 2, Main 3, then the four Aux together) |
| 12.5 s | bridge |
| 16.5 s | hangar bay |
| then | the 10 hull zones, one at a time in a random order, 1-3 s apart |

The engines then keep breathing and shimmering. The timings and the engine look are constants
near the top of `main_nano_esp32.ino` (`HULL_MIN_MS`/`HULL_MAX_MS`, `ENG_BASE` and so on).

## Building and flashing

Build with the **Espressif ESP32 core 3.x** (tested on 3.3.13). On an Apple Silicon Mac without
Rosetta, Arduino's own upload tool won't run, so compile with
`arduino-cli compile -b esp32:esp32:nano_nora --output-dir out <sketch>` and flash with Homebrew's
`dfu-util --device 0x2341:0x0070 -D out/<sketch>.ino.bin -R`. On core 3.x the board's boot code
keeps 3 of the 8 PWM channels for its RGB LED, so the sketches free them first; without that,
two engines stay dark.

## Status

The lighting circuit and sketches have been proven on a breadboard with the pin and engine test
sketches. The display base (and the D0 trigger in the main sketch) has not yet been built or run
on real hardware: the Pi code has only been run on a computer with simulated hardware.

**Bridge drop-out, found December 2026.** On the soldered boards (engines and bridge fitted) the
bridge went out at the end of the hull reveal and stayed out, while the engines carried on. The
soak test and a serial log ruled out the bridge LEDs, the D10 pin and the hull load. Turning off
the accent lights' PWM fixed it: that signal ran up the ribbon to Board 2 next to the bridge wire.
The accent lights were dropped (and Bluetooth and Wi-Fi with them, for a simple power-on show).
The fix is confirmed with the engines and bridge only, so it's worth watching the bridge again
once the hull and hangar LEDs are fitted.

## Licence

Personal/hobby project documentation, shared as-is for anyone building the same model.

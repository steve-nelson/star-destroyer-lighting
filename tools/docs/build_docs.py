"""Rebuild the documentation PDFs from the originals plus the edits listed below.

    .venv/bin/python tools/docs/build_docs.py

base/ holds the original build pack (November 2026, Bluetooth version). This
script copies each one, applies the changes listed here (in-place text edits,
dropped pages, regenerated pages) and writes the result into build/. To change
the docs, change this file (or the sketch, for the appendix) and run it again.
Never edit the PDFs in build/ by hand: the next run overwrites them.
"""
import os
import pymupdf
from pdfedit import swap, reflow, blank, find, renumber
from style import (P, table, checks, code, render, H1, H2, SUB, TITLE, BODY, SMALL, CODE9, Spacer, Preformatted)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
BASE = os.path.join(HERE, "base")
OUT = os.environ.get("DOCS_OUT", os.path.join(ROOT, "build"))   # DOCS_OUT=<dir> for a trial run
SKETCH = os.path.join(ROOT, "build", "main_nano_esp32.ino")

BG_FOOT = "Star Destroyer 1/2700 - Nano ESP32 build guide (generic edition)"
MSE_FOOT = "Star Destroyer 1/2700 - main sketch explained"
EP_FOOT = "Star Destroyer 1/2700 - engine presets"
W = 595.28 - 2 * 42.52       # text width


def pdf(data):
    return pymupdf.open("pdf", data)


def assemble(base, plan):
    """plan: list of original page numbers (1-based) or PDF bytes (regenerated pages), in final order."""
    out = pymupdf.open()
    for item in plan:
        if isinstance(item, int):
            out.insert_pdf(base, from_page=item - 1, to_page=item - 1)
        else:
            out.insert_pdf(pdf(item))
    return out


def save(doc, name):
    doc.set_metadata({})
    doc.save(os.path.join(OUT, name), garbage=4, deflate=True, no_new_id=True)
    print(f"{name}: {doc.page_count} pages")


# ---------------------------------------------------------------- zone map
def zone_map(page):
    swap(page, "67 fibre LEDs in all (50 hull + 5 bridge + 5 hangar + 7 engines), plus the 6 SMD accents.",
         "67 fibre LEDs in all (50 hull + 5 bridge + 5 hangar + 7 engines).")
    swap(page, "Board 2 - hull, bridge and accent", "Board 2 - hull and bridge")
    swap(page, "6 SMD", "spare")
    swap(page, "Accent - 3 SMD each side, one plug", "Accent - spare socket, not used")


# ---------------------------------------------------------------- build guide
def bg_page1(stage_pages):
    timeline = [["When", "What happens"],
                ["Power on", "Main engine 1 spools up (3 s smooth fade)"],
                ["2.5 s / 5 s", "Main engines 2 and 3 spool up"],
                ["8 s", "All four secondary engines spool up together"],
                ["12.5 s", "Bridge zone lights"],
                ["16.5 s", "Hangar bay zone (underside) lights"],
                ["Then", "One hull zone at a time lights in random order, every 1-3 s (average 2 s), until all 10 zones "
                         "are on - about 35 s after power-on. Engines keep breathing and shimmering."],
                ["Power off", "Unplug the charger: everything goes off. Plug it in again to replay the show."]]
    stages = [["Stage", "Job", "Page"], ["-", "Parts list", 2]] + [
        [s, j, stage_pages[s]] for s, j in [
            ("1", "Test fit the two controller boards in the hull (do this first)"),
            ("2", "Set up the Arduino software and test the Nano ESP32"),
            ("3", "Make the 19 LED clusters"),
            ("4", "Build the controller boards"),
            ("5", "Test every channel with the pin tester"),
            ("6", "Upload the sketch"),
            ("7", "Tune the engine look"),
            ("8", "Prepare and install the fibre optics"),
            ("9", "Mount and tidy the final build"),
            ("10", "Power up the pole (USB-C PD board) and troubleshooting"),
            ("Appendix", "Main sketch (copy into the Arduino IDE)")]]
    story = [
        P("Star Destroyer 1/2700", TITLE),
        P("Fibre-optic lighting - Arduino Nano ESP32 build guide", SUB),
        P("Print this guide and tick each box as you go. Work one stage at a time and test before moving on."),
        P("What you are building", H2),
        P("A small <b>Arduino Nano ESP32</b> (45 x 18 mm) controls 19 lighting channels through three "
          "<b>TBD62083APG driver chips</b>: 7 engine channels with soft start, breathing and independent shimmer, and "
          "12 zones. Each zone is a cluster of LEDs feeding one bundle of fibre optics: 10 hull zones of 5 LEDs, a "
          "bridge zone of 5 LEDs (two for the bridge towers, three for the raised upper-hull section) and a hangar bay "
          "zone of 5 LEDs. That is 67 LEDs in total. There is no app or switch: plug in the charger and the show "
          "starts by itself, unplug it and everything goes off.", BODY),
        P("<b>Power requirement: a single 5 V USB-C charger</b> (any phone charger capable of USB-C Power Delivery is "
          "fine), feeding a USB-C PD breakout board in the base. No mains wiring, battery pack or other power supply is "
          "needed - the breakout board is what turns a standard charger into the clean 5 V rail the electronics run "
          "from. When you plug in the power the lights come on in this order:", BODY),
        table(timeline, [100, W - 100]),
        P("Stages", H2),
        table(stages, [70, W - 70 - 60, 60]),
        P("The engine PWM uses the ESP32 LEDC calls from the Espressif documentation; the page after the board layout "
          "lists exactly what the manufacturers document. The design has been proven on a breadboard with the engine "
          "and pin test sketches. Stage 5", SMALL),
    ]
    return render(story, BG_FOOT, 1)


def bg_stage6(page_no):
    story = [
        P("Stage 6 - Upload the sketch", H1),
        checks([
            "With the Nano still connected to your computer by USB, open a new IDE window and copy the "
            "<b>Appendix (main sketch)</b> in full.",
            "Click Upload. If the compile fails with an error about an \"ledc\" function not declared, check your "
            "installed \"Arduino ESP32 Boards\" version against the engine PWM page - the sketch expects either the "
            "core 2.x or 3.x function names. The sketch is fully commented, and the companion <b>Main sketch "
            "explained</b> document walks through how the engine lighting maths works, with worked examples.",
            "With the charger switched on as in Stage 5 (the USB lead powers only the Nano, not the LEDs), the show "
            "starts as soon as the upload finishes: the engines spool up in order, then the bridge, the hangar bay, "
            "and the hull zones one at a time. Everything is lit about 35 seconds after power-on.",
            "Unplug the USB lead and plug it back in. The show should start again from the beginning.",
        ]),
        Spacer(1, 10),
        P("How the show is switched on and off", H2),
        P("There is no app, button or switch: <b>power on is ON and power off is OFF</b>. The show starts every time "
          "the Nano gets power and runs until the power is removed, so in the finished model you plug in the charger "
          "to start it and unplug it to stop it.", SMALL),
        P("Notes: earlier versions of this guide controlled the lights from the Bluefruit Connect phone app over "
          "Bluetooth, with engine presets and accent lights. Those were dropped in December 2026 to keep the build "
          "simple and reliable: the accent lights' fading signal was upsetting the bridge channel. If the show does "
          "not start, see Troubleshooting.", SMALL),
    ]
    return render(story, BG_FOOT, page_no)


def bg_stage7(page_no):
    look = [["Setting", "Value", "What it does"],
            ["ENG_BASE", "0.82", "Resting brightness once spooled up (0.0-1.0)."],
            ["ENG_DEPTH", "0.12", "Breathing depth: how much the engines swell and fade."],
            ["ENG_PERIOD", "5.0", "Breath time: seconds for one rise and fall."],
            ["ENG_SHIMMER", "0.06", "Each engine's own small flicker."]]
    other = [["Setting", "Default", "What it does"],
             ["RAMP_MS", "3000", "Length of each soft start."],
             ["CH_START_MS", "0, 2500, 5000, 8000...", "When each engine starts after power-on."],
             ["HULL_MIN_MS /<br/>HULL_MAX_MS", "1000 / 3000", "Range of random gaps between hull zones."],
             ["HANGAR_ON_MS", "16500", "When the hangar bay lights after power-on (4 s after the bridge)."],
             ["PWM_FREQ / PWM_BITS", "5000 / 12", "Engine PWM frequency (Hz) and resolution (bits). Matches the "
                                                  "Espressif LEDC example."]]
    story = [
        P("Stage 7 - Tune the engine look", H1),
        P("The engine look and the show timings are values near the top of the sketch. To change one, edit the "
          "value, re-upload, and check by eye."),
        P("Engine look", H2),
        table(look, [100, 60, W - 160]),
        P("Keep base + depth + shimmer at or below 1.0, or the top of each breath is clipped flat. These are the old "
          "<b>High</b> preset. For reference, the other old presets (base / depth / period / shimmer) were Low 0.35 / "
          "0.08 / 8 / 0.03, Medium 0.70 / 0.15 / 6 / 0.06 and Battle 0.60 / 0.30 / 3 / 0.10.", SMALL),
        P("Other settings", H2),
        table(other, [147.8, 102, W - 249.8]),
    ]
    return render(story, BG_FOOT, page_no)


def bg_appendix(page_no):
    story = [
        P("Appendix - Main sketch (Nano ESP32)", H1),
        P("The pin tester sketch used in Stage 5 (pin_test_nano.ino) is not reprinted here - it lives in the "
          "companion Testing document set, alongside the breadboard diagrams it was written for. This appendix has "
          "the main sketch only."),
        P("This sketch is commented throughout. For a plain-language, worked-example walkthrough of the trickier "
          "parts - the maths behind the engine spool-up, breathing, shimmer and gamma correction, and the show "
          "timeline - see the companion document Main sketch explained, rather than relying on the comments alone.",
          SMALL),
        code(open(SKETCH).read()),
    ]
    return render(story, BG_FOOT, page_no)


def build_guide():
    base = pymupdf.open(os.path.join(BASE, "build_guide.pdf"))
    old = lambda n: n if n <= 18 else n - 2    # pages 19-20 (accent lights) are dropped
    stage_pages = {"1": 15, "2": 16, "3": 17, "4": old(21), "5": old(29), "6": old(30), "7": old(31),
                   "8": old(32), "9": old(33), "10": old(34), "Appendix": old(37)}

    # in-place edits on the pages that are kept
    pg = lambda n: base[n - 1]
    reflow(pg(2), "4. Bluefruit Connect app", "the Bluetooth approach.",
           "4. No app needed: the show starts by itself whenever the model is powered.")
    swap(pg(2), "Accent lights, one per SMD LED, on the junction", "Not needed (the accent lights were dropped).")
    swap(pg(2), "boards.", "", whole_line=True)
    swap(pg(2), "Accent lights. Pick the colour you want; check the leads", "Not needed (the accent lights were dropped).")
    swap(pg(2), "are not wired for 9-12 V with a resistor already fitted.", "")
    swap(pg(2), "Two accent junction boards, 3 strips x 11 holes each.", "Not needed (the accent lights were dropped).")
    swap(pg(3), "21 + spares", "20 + spares")
    swap(pg(3), "One per LED cluster, one for the accent lights, plus one", "One per LED cluster, plus one for the test")
    swap(pg(3), "for the test lead. Or crimp your own: XHP-2 housings,", "lead. Or crimp your own: XHP-2 housings,")
    swap(pg(3), "LED cluster daisy chains (Stage 3), and the accent-light", "LED cluster daisy chains (Stage 3).")
    swap(pg(3), "runs to the two junction boards.", "")
    swap(pg(3), "Insulates the copper side of the accent junction boards.", "Not needed (the accent lights were dropped).")
    reflow(pg(4), "Every channel (7 engines, 12 zones and the accent lights)", "(PWM).",
           "Every channel (7 engines and 12 zones) works the same way. A cluster of LEDs is switched by one channel of a "
           "**driver chip**. The Nano ESP32 pin only sends a small 3.3 V signal to the chip, and the LEDs are powered "
           "from the 5 V supply through the chip. That is why 3.3 V logic is fine: the driver input switches on above "
           "2.5 V. An engine is a cluster of just one LED, and the Nano dims it by pulsing the pin (PWM).")
    swap(pg(4), "Accent lights", "Spare (accent)")
    swap(pg(4), "6 SMD (3 per", "none")
    swap(pg(4), "side)", "", whole_line=True)
    swap(pg(4), "Your choice", "-")
    swap(pg(4), "1 k", "-", whole_line=True)
    reflow(pg(4), "Total current with everything on", "Nano ESP32 with Bluetooth running.",
           "Total current with everything on is about 0.5-0.6 A (estimated): roughly 60 zone LEDs x 6 mA, the engines, "
           "and the Nano ESP32.")
    swap(pg(5), "the 20 channels are not", "the 19 channels are not")
    swap(pg(7), "Accent lights (PWM fade)", "Spare (was accent lights)")
    swap(pg(7), "Accent lights", "Spare (was accent lights)")
    swap(pg(8), "Driver B = Accent lights, Hull 6", "Driver B = spare accent socket, Hull 6")
    swap(pg(9), "Driver B input 1 (accent lights)", "Driver B input 1 (spare accent socket)")
    swap(pg(9), "the bridge and the accent lights, split", "the bridge and the spare accent, split")
    swap(pg(11), "and run the full light show from the app, before you close the hull or make",
         "and run the full light show, before you close the hull or make")
    swap(pg(14), "The seven engine channels and the accent channel use all 8 available.",
         "The seven engine channels use seven of the 8 available.")
    swap(pg(17), "Stage 3 - Make the 19 LED clusters and the accent lights", "Stage 3 - Make the 19 LED clusters")
    swap(pg(21), "Accent lights", "Spare (accent)")
    swap(pg(29), "Plug the LED clusters' XH plugs and the accent lead into their headers on both boards (they only fit",
         "Plug the LED clusters' XH plugs into their headers on both boards (they only fit")
    swap(pg(29), "to 10, then the accent lights.", "to 10, then a pause on the spare accent socket.")
    blank(pg(33), find(pg(33), "Keep the Nano away from large metal parts") + (-40, -2, 0, 2))
    reflow(pg(33), "Glue the two accent junction boards", "accent lead into the Accent socket",
           "No accent lights to fit: the Accent socket on Board 2's stern edge stays empty.")
    reflow(pg(33), "Run the full show from the app", "stays broken.",
           "**Run the full show and check every channel once more.** This is your last chance: the pole joint is now "
           "soldered and the hull is about to be glued shut, so anything you cannot fix now stays broken.")
    reflow(pg(35), "Switch on the charger. Open the app", "unplug the charger to power down completely.",
           "Switch on the charger. The show starts by itself; unplug the charger to switch everything off.")
    # troubleshooting
    swap(pg(36), "Compile error about Bluetooth", "Compile error about ledc")
    swap(pg(36), "or ledc", "", whole_line=True)
    swap(pg(36), "sketch expects either the core 2.x or 3.x function names, and the Bluetooth calls may",
         "sketch expects either the core 2.x or 3.x function names.")
    swap(pg(36), "need adjusting for your installed version.", "")
    swap(pg(36), "StarDestroyer not in the app list", "Show does not start at power-on")
    swap(pg(36), "Check the sketch uploaded and the board is powered. Close and reopen the app, and",
         "Check the sketch uploaded and the Nano is powered through its USB-C port.")
    swap(pg(36), "allow Bluetooth access. Move the phone closer.", "Re-upload the sketch.")
    swap(pg(36), "App connects but buttons do", "Bridge goes out when the")
    swap(pg(36), "nothing", "hull reveal ends", whole_line=True)
    swap(pg(36), "Use Controller then Control Pad, not another screen. Try button 1. Re-upload the sketch.",
         "Use the sketch in this guide. testing/bridge_soak_nano helps find the cause.")
    swap(pg(36), "One accent LED dark, the", "LEDs dark, Nano running")
    swap(pg(36), "others fine", "on computer USB", whole_line=True)
    swap(pg(36), "That LED is the wrong way round, or its fine lead has not soldered through the enamel.",
         "The computer's USB lead powers only the Nano, not the LEDs. Switch on the")
    swap(pg(36), "Check its pad on the junction board.", "charger as well.")
    zone_map(pg(45))

    plan = [bg_page1(stage_pages)] + list(range(2, 19)) + list(range(21, 30)) + \
           [bg_stage6(old(30)), bg_stage7(old(31))] + list(range(32, 37)) + [bg_appendix(old(37))]
    doc = assemble(base, plan)
    doc.insert_pdf(base, from_page=44, to_page=44)    # zone map, always the last page
    renumber(doc)
    save(doc, "build_guide.pdf")


# ---------------------------------------------------------------- main sketch explained
def mse_page1():
    funcs = [["Function", "Called from", "What it does"],
             ["setup()", "automatically, once", "Configures pins, starts the engine PWM, randomises the shimmer and "
                                                 "hull order, and starts the display base."],
             ["loop()", "automatically, forever", "Updates the engines and runs the show timeline."],
             ["updateEngines()", "loop(), every 20 ms", "Works out each engine's brightness, about 50 times a second."],
             ["shuffleHull()", "setup()", "Picks a random order for the 10 hull zones to light up in."]]
    story = [
        P("Main sketch explained", TITLE),
        P("A plain-language walkthrough of main_nano_esp32.ino", SUB),
        P("What this document is for", H2),
        P("This is the companion to <b>Appendix B</b> of the Star Destroyer Nano ESP32 build guide, which is the main "
          "sketch (<b>main_nano_esp32.ino</b>) itself - it now has comments throughout explaining what each part does. "
          "This document does not repeat the build steps; it picks out the handful of parts that are genuinely a bit "
          "fiddly - the maths behind the engine lighting effect, and the show timeline - and walks through them "
          "slowly, with real numbers plugged in, rather than just a one-line comment. Read it alongside the sketch "
          "itself, not instead of it."),
        P("How the sketch is organised", H2),
        P("Every Arduino sketch has exactly two special functions. <b>setup()</b> runs once, the moment the board is "
          "powered on or reset - it is where pins are configured, and anything else that only needs doing once "
          "happens. <b>loop()</b> then runs over and over again, forever, for as long as the board has power - often "
          "hundreds of times a second. Almost everything the show does happens inside loop(), which checks the clock "
          "and calls out to a handful of smaller helper functions to do the actual work. The table below is the map "
          "of those helper functions."),
        table(funcs, [147.8, 141.7, W - 289.5]),
        Spacer(1, 6),
        P("There is no on/off state to keep track of: the show starts the moment the board is powered and runs until "
          "the power is removed. (Earlier versions had IDLE, RUNNING and FADING states for the phone app's ON and OFF "
          "buttons; the app was dropped in December 2026.)"),
    ]
    return render(story, MSE_FOOT, 1)


def mse_timeline(page_no):
    rows = [["Time after power-on", "Event"],
            ["0.0 s", "Engine 1 starts its 3-second spool-up"],
            ["2.5 s", "Engine 2 starts its spool-up"],
            ["5.0 s", "Engine 3 starts its spool-up"],
            ["8.0 s", "Engines 4, 5, 6 and 7 all start their spool-up together"],
            ["12.5 s", "Bridge lights switch on; the first hull zone's reveal time is picked (1-3 s from now)"],
            ["16.5 s", "Hangar bay lights switch on"],
            ["varies", "Hull zones appear one at a time, 1-3 s apart (randomly, re-picked after each one), until all 10 "
                       "are lit - about 35 s after power-on"]]
    story = [
        P("The show timeline: how loop() decides when things happen", H1),
        P("Every timed event in the show - an engine starting, the bridge or hangar bay lighting up, each hull zone "
          "appearing - is scheduled as \"this many milliseconds after power-on\", not as a real clock time. "
          "<b>millis()</b> counts the milliseconds since the board was powered, so loop() simply checks, on every "
          "single pass, whether <i>millis()</i> has reached each event's scheduled time yet."),
        table(rows, [102, W - 102]),
        Spacer(1, 4),
        P("A flag per event (bridgeOn, hangarOn, and the count nextHull) makes sure each one only fires once, the first "
          "time its scheduled moment is reached, rather than re-triggering on every single pass through loop() after "
          "that moment has passed."),
        P("Why millis() instead of delay()?", H2),
        P("delay(5000) would pause the entire sketch for 5 seconds, during which nothing else could happen - the "
          "engines would freeze mid-breath. Checking millis() instead lets loop() keep running continuously, thousands "
          "of times a second, so the engines keep breathing and shimmering smoothly no matter what else the show is "
          "doing at that moment. This is the standard way to handle timing in any Arduino sketch that has to keep "
          "several things moving at once, and it is used throughout this one."),
    ]
    return render(story, MSE_FOOT, page_no)


def main_sketch_explained():
    base = pymupdf.open(os.path.join(BASE, "main_sketch_explained.pdf"))
    pg = lambda n: base[n - 1]
    swap(pg(2), "updateEngines() and updateFade() is for,", "updateEngines() is for,")
    reflow(pg(2), "The ESP32-S3 has 8 of these PWM channels.", "steady glow at ACCENT_LEVEL.",
           "The ESP32-S3 has 8 of these PWM channels. The 7 engines use seven of them; the eighth is spare (it used to "
           "fade the accent lights, which have been dropped).")
    swap(pg(5), "while the show is RUNNING,", "from power-on,")
    reflow(pg(5), "Once fully spooled up, the engines", "completing one full rise-and-fall cycle every 6 seconds.",
           "Once fully spooled up, the engines do not sit at a perfectly flat brightness - they slowly rise and fall "
           "together, like breathing, using a sine wave shared by every engine: breath = depth × sin(2 × pi × t / period), "
           "with t in seconds since power-on. With ENG_DEPTH 0.12 and ENG_PERIOD 5 s, this gently adds and subtracts "
           "up to 0.12, completing one full rise and fall every 5 seconds.")
    reflow(pg(5), "breathPhase counts from 0.0 to 1.0", "from where it was, faster or slower.",
           "The breath is worked out straight from the clock on every tick, so nothing has to be remembered between "
           "ticks.")
    reflow(pg(5), "On top of the shared breathing", "independent, natural flicker rather than a repeating pattern.",
           "On top of the shared breathing, each engine also gets its own small, fast, slightly irregular flicker, so "
           "that all 7 engines do not look identical. This is done by blending two sine waves of different speed for "
           "each engine, scaled by ENG_SHIMMER (0.6 of one plus 0.4 of the other), using random frequencies and "
           "starting points that setup() picked once at power-up and stored in the per-engine arrays f1, f2, p1, p2. "
           "Because every engine has its own random values, no two engines flicker in exact sync, which is what makes "
           "it look like independent, natural flicker rather than a repeating pattern.")
    reflow(pg(5), "The three are combined as:", "appearing at full strength immediately",
           "The three are combined as: level = ramp × (base + breath + shimmer), where base, depth and shimmer are the "
           "ENG_BASE, ENG_DEPTH and ENG_SHIMMER settings near the top of the sketch. Multiplying by ramp (rather than just adding it in) is what makes the whole brightness - "
           "breathing, shimmer and all - fade in together during the spool-up, instead of the breathing and shimmer "
           "appearing at full strength immediately while only the base brightness ramps up.", extra_lines=1)
    reflow(pg(7), "Notice the two columns agree", "to \"drop off a cliff\" near the end.",
           "Notice the two columns agree at the very top and bottom, but the gamma-corrected duty is much lower than the "
           "plain one in the middle - that lower value is what actually looks evenly \"half as bright\" to a human eye, "
           "even though the number itself is far from half of 4095.")
    swap(pg(7), "curShimmer * (0.6*sin(...) + 0.4*sin(...));", "ENG_SHIMMER * (0.6*sin(...)+0.4*sin(...));")
    swap(pg(7), "(curBase + breath + shimmer);", "(ENG_BASE + breath + shimmer);")
    swap(pg(8), "every time the show starts", "every time the board starts")
    plan = [mse_page1(), 2, 5, 7, 8, mse_timeline(6)]   # 3-4 (Bluetooth protocol) and 6 (presets) dropped
    doc = assemble(base, plan)
    renumber(doc)
    save(doc, "main_sketch_explained.pdf")


# ---------------------------------------------------------------- engine presets
def engine_presets():
    look = [["Setting", "Value", "What it does"],
            ["ENG_BASE", "0.82", "Resting brightness once spooled up (0.0-1.0)"],
            ["ENG_DEPTH", "0.12", "How far the engines swell and fade as they breathe"],
            ["ENG_PERIOD", "5.0", "Seconds for one breath"],
            ["ENG_SHIMMER", "0.06", "Each engine's own small flicker"]]
    old = [["Preset", "Base", "Breathing depth", "Breath time", "Shimmer", "Look"],
           ["Low", "0.35", "0.08", "8 s", "0.03", "Subtle display look"],
           ["Medium", "0.70", "0.15", "6 s", "0.06", "The original look"],
           ["High", "0.82", "0.12", "5 s", "0.06", "Bright - the one the sketch now uses"],
           ["Battle", "0.60", "0.30", "3 s", "0.10", "Dramatic: deep, fast breathing and strong shimmer"]]
    story = [
        P("Engine presets", H1),
        P("The presets have been retired. The main sketch now has <b>one fixed engine look</b> - the old <b>High</b> "
          "preset - and no phone app, so there is nothing to switch between. The hull zones, bridge and hangar simply "
          "switch on during the show as before. The look is set by four values near the top of main_nano_esp32.ino:"),
        table(look, [100, 60, W - 160]),
        Spacer(1, 4),
        P("To change the look, edit the values and upload again. Keep base + depth + shimmer at or below 1.0, or the "
          "top of each breath is clipped flat.", SMALL),
        P("The old presets, for reference", H2),
        table(old, [56.7, 45.4, 79.4, 62.4, 51, W - 294.9]),
        Spacer(1, 4),
        P("To use one of these instead, copy its four numbers into ENG_BASE, ENG_DEPTH, ENG_PERIOD and ENG_SHIMMER. "
          "Stage 7 of the build guide and the Main sketch explained document cover the engine look in more detail.",
          SMALL),
    ]
    save(pdf(render(story, EP_FOOT, 1)), "engine_presets.pdf")


# ---------------------------------------------------------------- perfboard stages
def perfboard_stages():
    base = pymupdf.open(os.path.join(BASE, "perfboard_build_stages.pdf"))
    pg = lambda n: base[n - 1]
    reflow(pg(1), "Short stages you can do one session at a time.", "Board 2 (Stages 7-8).",
           "Short stages you can do one session at a time. Each ends with tests: do not move on until every box is "
           "ticked. Board 1 carries the Nano and Driver C (the 7 engines and the hangar bay); Board 2 carries Driver A "
           "and Driver B (the 10 hull zones, the bridge and a spare accent socket). Build Board 1 completely first "
           "(Stages 1-6), then Board 2 (Stages 7-8).")
    swap(pg(1), "21 + spares", "20 + spares")
    swap(pg(1), "One per cluster, one for the accent lights,", "One per cluster,")
    swap(pg(1), "Accent lights: stripboard, 6 x 1 k resistors, 6 pre-wired SMD LEDs (no",
         "Accent lights: not needed (dropped in December 2026)")
    swap(pg(1), "built-in resistor)", "")
    swap(pg(1), "2 boards / 6 / 6", "-")
    swap(pg(1), "Two junction boards, 3 x 11 holes (page 9)", "-")
    swap(pg(13), "turn: engines 1-7, bridge, hangar (Board 1), Hull 1-10 in socket order, then the accent lights.",
         "turn: engines 1-7, bridge, hangar (Board 1), Hull 1-10 in socket order, then the spare accent socket.")
    swap(pg(13), "Plug in all 19 LED clusters (Stage 3 of the build guide) and the accent lead with both junction boards",
         "Plug in all 19 LED clusters (Stage 3 of the build guide), then upload the main sketch.")
    swap(pg(13), "(Board 2's Accent socket), then upload the main sketch.", "")
    swap(pg(13), "Run the show from the Bluefruit Connect app, ON then OFF.",
         "Power up: the show starts by itself. Unplug to switch off.")
    swap(pg(13), "All 20 channels behave correctly in the show; engines breathe and shimmer, and the accent lights",
         "All 19 lit channels behave correctly in the show, and the engines breathe and shimmer.")
    swap(pg(13), "fade up to a steady glow.", "")
    doc = assemble(base, [n for n in range(1, base.page_count + 1) if n != 9])   # page 9: accent junction boards
    renumber(doc)
    save(doc, "perfboard_build_stages.pdf")


def board_zone_map():
    base = pymupdf.open(os.path.join(BASE, "board_zone_map.pdf"))
    zone_map(base[0])
    save(base, "board_zone_map.pdf")


if __name__ == "__main__":
    build_guide()
    main_sketch_explained()
    engine_presets()
    perfboard_stages()
    board_zone_map()

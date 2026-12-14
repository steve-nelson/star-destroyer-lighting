// Star Destroyer lighting - ARDUINO NANO ESP32
// Power on = show on. There is no app, button, Bluetooth or Wi-Fi: the show
// starts the moment the USB-C charger is plugged in and runs until it is
// unplugged. About 35 seconds after power-on the whole ship is lit:
//   0-11 s    engines spool up one after another
//   12.5 s    bridge
//   16.5 s    hangar bay
//   then      the 10 hull zones, one at a time in a random order, 1-3 s apart
// After that the engines keep breathing and shimmering, everything else stays on.
//
// All 19 lighting channels go through TBD62083APG driver chips, so a HIGH pin
// switches a channel on. Pins are 3.3 V logic. The hangar bay is on Board 1
// (Nano A2 -> Driver C input 8).
//
// Why no accent lights any more: their PWM signal ran up the ribbon to Board 2
// right next to the bridge wire, and with it running the bridge went out every
// time the hull reveal finished. With the accent PWM gone the bridge stays on.
// D9 (the old accent pin) is simply held LOW.
//
// Engine PWM uses the ESP32 LEDC peripheral, documented by Espressif:
//   - Arduino ESP32 core 2.x (Arduino's Nano ESP32 package is based on 2.x):
//       ledcSetup(channel, freq, bits); ledcAttachPin(pin, channel); ledcWrite(channel, duty)
//   - Arduino ESP32 core 3.x:
//       ledcAttach(pin, freq, bits); ledcWrite(pin, duty)
// The sketch picks the right calls automatically. ESP32-S3: 8 LEDC channels,
// 1-14 bit resolution. Settings below (5 kHz, 12-bit) match Espressif's own
// LEDC software-fade example.
//
// Board package: "Arduino ESP32 Boards" > Arduino Nano ESP32
// Keep Tools > Pin Numbering on "By Arduino pin (default)".
//
// ---------------------------------------------------------------------------
// HOW TO READ THIS FILE
// Top to bottom: pin and timing settings, a handful of small helper
// functions, and finally the two functions every Arduino sketch has -
// setup() (runs once at power-up) and loop() (runs over and over, forever,
// for as long as the board is on). The companion document "Main sketch
// explained" walks through the engine lighting maths with worked examples.
// ---------------------------------------------------------------------------

#include <math.h>
#if __has_include("esp_arduino_version.h")
#include "esp_arduino_version.h"   // only exists on newer ("core 3.x") installs - used below to detect which one we have
#endif

// Arduino's ESP32 support has changed its PWM function names between major
// versions. This checks which version is installed and remembers the answer
// in PWM_CORE_V3 (1 = new core 3.x names, 0 = older core 2.x names), so the
// rest of the sketch can just write "#if PWM_CORE_V3" wherever it needs to
// call a PWM function, instead of repeating this check everywhere.
#if defined(ESP_ARDUINO_VERSION_MAJOR) && (ESP_ARDUINO_VERSION_MAJOR >= 3)
#define PWM_CORE_V3 1
#else
#define PWM_CORE_V3 0
#endif

// ---------- PINS ----------
// Engines: 7 PWM channels (driver C, inputs 1-7)
// These are the only 7 pins that get dimmed/pulsed (see "Engine PWM" below).
// Every other lighting channel is a simple on/off digital pin.
const uint8_t N_CH = 7;
const uint8_t CH_PINS[N_CH] = {D2, D3, D4, D5, D6, D7, D8};
// Zones - these just switch fully on or fully off, they never dim.
const uint8_t BRIDGE_PIN = D10;    // Board 2, driver A, input 8 -> Bridge header
const uint8_t HANGAR_PIN = A2;     // Board 1, driver C, input 8 -> Hangar socket (T6/T7)
// Hull 1-10 in socket order on Board 2: Hull 1-5 left edge, Hull 6-10 right edge.
const uint8_t HULL_PINS[] = {D12, A0, A3, A5, A7, D11, D13, A1, A4, A6};
const uint8_t N_HULL = sizeof(HULL_PINS);   // works out to 10 automatically from the list above
const uint8_t OLD_ACCENT_PIN = D9;          // Board 2, driver B, input 1 - unused, held LOW

// Display base trigger: HIGH while the show runs. Third pole wire, through
// 1 kOhm in the base, to the Raspberry Pi's GPIO26 (see display_base/).
// D0, not D1: D1 is the serial TX pin and chatters at power-on.
const uint8_t DISPLAY_TRIGGER_PIN = D0;

// ---------- ENGINE PWM (LEDC) ----------
// PWM (pulse-width modulation) is how a digital pin - which can only be fully
// on or fully off - is made to look dimmed: it is switched on and off very
// fast (here, 5000 times a second), and the fraction of each cycle spent on
// is the "duty cycle". A duty of 0 looks off, half the maximum looks half
// bright, and the maximum duty looks fully on. The ESP32's LEDC peripheral
// does this switching in hardware, so the sketch only has to choose a duty
// value and the chip handles the actual on/off switching by itself.
const uint32_t PWM_FREQ = 5000;                    // how many on/off cycles per second (Hz)
const uint8_t PWM_BITS = 12;                       // duty is stored as a 12-bit number...
const uint32_t PWM_MAX = (1UL << PWM_BITS) - 1;    // ...so the brightest possible duty is 2^12 - 1 = 4095

// ---------- TIMING (milliseconds after power-on) ----------
// CH_START_MS[1] = 2500 means "engine 2 starts 2.5 seconds after power-on".
const unsigned long CH_START_MS[N_CH] = {0, 2500, 5000, 8000, 8000, 8000, 8000};  // one start time per engine, in the same order as CH_PINS
const unsigned long RAMP_MS = 3000;           // how long each engine takes to smoothly spool up once its start time arrives
const unsigned long BRIDGE_ON_MS = 12500;     // when the bridge lights switch on
const unsigned long HANGAR_ON_MS = 16500;     // when the hangar bay lights switch on
const unsigned long HULL_MIN_MS = 1000;       // hull zones light up one at a time, waiting at least this long between zones...
const unsigned long HULL_MAX_MS = 3000;       // ...and at most this long, picked randomly each time (see loop(), below)
const unsigned long UPDATE_MS = 20;           // how often the engine brightness is recalculated (50 times a second)

// ---------- ENGINE LOOK (tweak these) ----------
// Four numbers shape how the engines look once they are running - see
// updateEngines() further down for exactly how each one is used:
//   ENG_BASE    - resting brightness once spooled up (0.0-1.0)
//   ENG_DEPTH   - how far brightness rises and falls as the engines "breathe"
//   ENG_PERIOD  - how many seconds one breath (one rise-and-fall cycle) takes
//   ENG_SHIMMER - how much small, fast, random-looking flicker is layered on top
// Keep base + depth + shimmer at or below 1.0, or the brightest part of each
// breath gets clipped flat. These are the old "High" preset.
const float ENG_BASE = 0.82, ENG_DEPTH = 0.12, ENG_PERIOD = 5.0, ENG_SHIMMER = 0.06;
const float GAMMA = 2.2;             // reshapes the fade curve so it looks smooth and natural to the eye, not linear

// Per-engine "shimmer" randomness (see updateEngines()). Each engine gets
// its own pair of random flicker speeds (f1/f2) and starting points (p1/p2)
// so that the seven engines do not all flicker in exact unison.
float f1[N_CH], f2[N_CH], p1[N_CH], p2[N_CH];
uint8_t order[N_HULL];               // a shuffled list of hull-zone indexes - see shuffleHull()
uint8_t nextHull = 0;                // how many hull zones have been switched on so far
bool bridgeOn = false, hangarOn = false;
unsigned long lastTick = 0;          // millis() value the last time updateEngines() ran
unsigned long nextHullTime = 0;      // millis() value at which the next hull zone should switch on

// Turns on the LEDC hardware PWM channel for each of the 7 engine pins.
void pwmBegin() {
#if PWM_CORE_V3
  // The Nano ESP32's core 3.x boot code fades the on-board RGB LED with
  // analogWrite(), which quietly keeps 3 of the 8 LEDC channels. Without this,
  // only 5 are left and two of the engines stay dark. Freeing them (and
  // leaving the RGB LED off - it's active-low) gives them back to the model.
  for (uint8_t p : {LED_RED, LED_GREEN, LED_BLUE}) { ledcDetach(p); pinMode(p, OUTPUT); digitalWrite(p, HIGH); }
#endif
  for (uint8_t i = 0; i < N_CH; i++) {
#if PWM_CORE_V3
    ledcAttach(CH_PINS[i], PWM_FREQ, PWM_BITS);   // newer core: pick the pin directly, channel number is handled internally
#else
    ledcSetup(i, PWM_FREQ, PWM_BITS);             // older core: set up PWM "channel" i (0-6, one per engine)...
    ledcAttachPin(CH_PINS[i], i);                 // ...then connect that channel to the actual engine pin
#endif
  }
}

// Sets one engine's brightness. i is the engine's index into CH_PINS/CH_START_MS
// (0-6), and duty is how bright (0 = off, PWM_MAX = fully on).
void setEngine(uint8_t i, uint32_t duty) {
  if (duty > PWM_MAX) duty = PWM_MAX;   // safety clamp - never ask for more than the hardware supports
#if PWM_CORE_V3
  ledcWrite(CH_PINS[i], duty);          // newer core: write is addressed by pin
#else
  ledcWrite(i, duty);                   // older core: write is addressed by the channel number set up in pwmBegin()
#endif
}

// A random float between lo and hi (inclusive-ish). random(0, 10000) gives a
// whole number from 0 to 9999, which is then scaled down to a 0.0-1.0
// fraction and stretched out to sit between lo and hi.
float randFloat(float lo, float hi) {
  return lo + (hi - lo) * (random(0, 10000) / 10000.0);
}

// Fills order[] with 0, 1, 2, ... N_HULL-1 and then shuffles that list into
// a random order, using the standard "Fisher-Yates shuffle" algorithm: walk
// backwards through the list, and at each position swap it with a random
// earlier-or-equal position. loop() uses it to decide which hull zone lights
// 1st, 2nd, 3rd and so on, so the order is different every power-on.
void shuffleHull() {
  for (uint8_t i = 0; i < N_HULL; i++) order[i] = i;
  for (uint8_t i = N_HULL - 1; i > 0; i--) {
    uint8_t j = random(i + 1);
    uint8_t t = order[i]; order[i] = order[j]; order[j] = t;
  }
}

// ---------------------------------------------------------------------------
// ENGINE BRIGHTNESS MATHS
// Called roughly 50 times a second (every UPDATE_MS). For each of the 7
// engines it works out a brightness between 0.0 and 1.0 by combining four
// effects, then converts that into a PWM duty value:
//   1. ramp   - a smooth 0->1 spool-up over RAMP_MS once the engine's start
//               time (CH_START_MS[i]) has arrived, using "smoothstep" easing
//               (x*x*(3-2*x)) instead of a straight line.
//   2. breath - a slow sine wave shared by all engines, so brightness rises
//               and falls together by up to ENG_DEPTH each way, once every
//               ENG_PERIOD seconds.
//   3. shimmer- a faster, smaller wobble, unique to each engine (its own
//               f1/f2/p1/p2 from setup()), so the engines flicker independently.
//   4. gamma  - pow(level, GAMMA) corrects for the eye not seeing brightness in
//               a straight line against duty cycle. See the companion document
//               for a worked example with real numbers.
// ---------------------------------------------------------------------------
void updateEngines(unsigned long now) {
  float t = now / 1000.0;   // seconds since power-on, for the breath and shimmer waves
  float breath = ENG_DEPTH * sin(TWO_PI * t / ENG_PERIOD);   // shared slow breathing wave, same for every engine
  for (uint8_t i = 0; i < N_CH; i++) {
    if (now < CH_START_MS[i]) { setEngine(i, 0); continue; }   // this engine hasn't started yet - stay off
    float x = (now - CH_START_MS[i]) / (float)RAMP_MS;   // 0.0 at this engine's start time, reaching 1.0 after RAMP_MS
    if (x > 1.0) x = 1.0;                                 // ...and staying at 1.0 (fully spooled up) after that
    float ramp = x * x * (3.0 - 2.0 * x);                 // "smoothstep" - turns the straight 0->1 ramp into an eased S-curve
    float shimmer = ENG_SHIMMER * (0.6 * sin(TWO_PI * f1[i] * t + p1[i]) +
                                   0.4 * sin(TWO_PI * f2[i] * t + p2[i]));   // two sine waves of different speed/phase give an irregular-looking flicker
    float level = ramp * (ENG_BASE + breath + shimmer);
    if (level < 0) level = 0;    // clamp - breath/shimmer could in theory push level slightly outside 0-1
    if (level > 1) level = 1;
    setEngine(i, (uint32_t)(pow(level, GAMMA) * PWM_MAX));   // gamma-correct, then scale 0.0-1.0 up to an actual PWM duty value
  }
}

// Runs once, automatically, when the board is powered up or reset.
void setup() {
  // --- Set every lighting pin to OUTPUT mode, all off ---
  for (uint8_t i = 0; i < N_CH; i++) pinMode(CH_PINS[i], OUTPUT);
  pwmBegin();
  for (uint8_t i = 0; i < N_CH; i++) setEngine(i, 0);
  for (uint8_t p : {BRIDGE_PIN, HANGAR_PIN, OLD_ACCENT_PIN}) { pinMode(p, OUTPUT); digitalWrite(p, LOW); }
  for (uint8_t i = 0; i < N_HULL; i++) { pinMode(HULL_PINS[i], OUTPUT); digitalWrite(HULL_PINS[i], LOW); }

  // --- Seed the random number generator ---
  // esp_random() reads the ESP32's built-in hardware random number
  // generator, so the shimmer pattern and hull order differ every power-on.
  randomSeed(esp_random() ^ micros());
  for (uint8_t i = 0; i < N_CH; i++) {
    f1[i] = randFloat(0.3, 0.9);    // each engine's two shimmer frequencies...
    f2[i] = randFloat(1.1, 2.3);
    p1[i] = randFloat(0, TWO_PI);   // ...and its two shimmer starting phases, so engines don't flicker in sync
    p2[i] = randFloat(0, TWO_PI);
  }
  shuffleHull();

  // --- Tell the display base to start its sequence ---
  pinMode(DISPLAY_TRIGGER_PIN, OUTPUT);
  digitalWrite(DISPLAY_TRIGGER_PIN, HIGH);
}

// Runs over and over, forever, for as long as the board has power. Each
// pass is very fast (much less than a millisecond), so all the "do this at
// the right moment" logic below works by checking millis() (milliseconds
// since power-on) rather than pausing with delay().
void loop() {
  unsigned long now = millis();

  // --- Update engine brightness, at most every UPDATE_MS ---
  if (now - lastTick >= UPDATE_MS) {
    lastTick = now;
    updateEngines(now);
  }

  // --- Timeline: switch zones on at their scheduled moments ---
  // Each check asks "has enough time passed yet?" on every pass through
  // loop(), and only acts the first time the answer becomes yes (the
  // bridgeOn/hangarOn flags and nextHull make sure of that).
  if (!bridgeOn && now >= BRIDGE_ON_MS) {
    digitalWrite(BRIDGE_PIN, HIGH);
    bridgeOn = true;
    // The first hull zone's time is only decided now, so the hull zones
    // always start appearing after the bridge, never before it.
    nextHullTime = now + random(HULL_MIN_MS, HULL_MAX_MS + 1);
  }
  if (!hangarOn && now >= HANGAR_ON_MS) {
    digitalWrite(HANGAR_PIN, HIGH);
    hangarOn = true;
  }
  // Reveal hull zones one at a time, in the shuffled order[], each one a
  // random gap (between HULL_MIN_MS and HULL_MAX_MS) after the previous one.
  if (bridgeOn && nextHull < N_HULL && now >= nextHullTime) {
    digitalWrite(HULL_PINS[order[nextHull]], HIGH);
    nextHull++;
    nextHullTime = now + random(HULL_MIN_MS, HULL_MAX_MS + 1);
  }
}

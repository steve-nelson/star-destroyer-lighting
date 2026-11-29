// ===========================================================================
// DISPLAY BASE TRIGGER - additions for main_nano_esp32.ino (lighting project)
// ===========================================================================
// What it does: the Nano's spare D0 pin goes HIGH while the light show is
// running and LOW when it stops. The Raspberry Pi in the display base watches
// that line (GPIO26) and plays the opening sequence when it goes HIGH. If the
// lights are switched off part-way through, the display fades out early.
//
// Wiring (third wire down the pole, next to +5 V and GND):
//   Nano D0 --> yellow pole wire --> [ 1 kΩ resistor, inline in the base ] --> Pi GPIO26 (physical pin 37)
// The grounds are already shared through the pole's GND wire.
// Both boards use 3.3 V logic, so no level shifter is needed. The resistor
// only limits current if something is ever wired wrongly.
//
// D0 is not used by the lighting design (A2 is now the accent lighting).
// Use D0, NOT D1: D1 is the ESP32-S3's serial transmit pin (GPIO43) and
// normally sends start-up messages at power-on, which the Pi could mistake
// for the show starting. D0 (GPIO44) stays quiet at start-up.
// If you ever use Serial1 for an external serial device, it needs D0 back;
// USB programming and the Serial Monitor are not affected.
// ===========================================================================

// 1) Add near the other pin definitions at the top of the sketch:
const uint8_t DISPLAY_TRIGGER_PIN = D0;

// 2) Add inside setup(), BEFORE anything that might call startShow()
//    (for example the START_ON_BOOT check):
//      pinMode(DISPLAY_TRIGGER_PIN, OUTPUT);
//      digitalWrite(DISPLAY_TRIGGER_PIN, LOW);

// 3) Add as the LAST line inside startShow():
//      digitalWrite(DISPLAY_TRIGGER_PIN, HIGH);   // tell the display base to start

// 4) Add as the FIRST line inside stopShow():
//      digitalWrite(DISPLAY_TRIGGER_PIN, LOW);    // tell the display base to stop

// That's all. The 2-hour automatic switch-off calls stopShow() too, so the
// line goes LOW then as well. If the sketch has any other place that ends the
// show without calling stopShow(), add the same LOW line there.

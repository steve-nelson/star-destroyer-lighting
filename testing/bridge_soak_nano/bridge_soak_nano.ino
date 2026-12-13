// BRIDGE SOAK TEST - ARDUINO NANO ESP32
// Finds out why the bridge goes out after a few minutes while the engines stay on,
// without taking the boards out of the model.
//
//   0:00  engines and bridge switched fully on and left on (no PWM, no Bluetooth, no Wi-Fi)
//   6:00  hull zones start switching on, one every 20 seconds, in pin order
//
// Watch the bridge and note the time on the Serial Monitor (115200) when it goes out.
//   Out before 6:00          -> the bridge circuit itself (a joint, the ribbon, Board 2, or heat)
//   Out just after "HULL n"  -> switching that hull pin on knocks the bridge out
//   Never goes out           -> something in the full show (PWM, radio, power) is involved
// Every 10 s it also prints "D10 pad", the voltage level the Nano actually sees on its
// own bridge pin: HIGH is fine; LOW while we're driving it HIGH means something is
// pulling the line down.

const uint8_t ENG_PINS[] = {D2, D3, D4, D5, D6, D7, D8};
const uint8_t BRIDGE_PIN = D10;
const uint8_t HULL_PINS[] = {D12, A0, A3, A5, A7, D11, D13, A1, A4, A6};   // same order as the main sketch
const uint8_t OTHER_PINS[] = {A2, D9, D0};                                 // hangar, accents, display trigger: held off
const unsigned long HULL_START_MS = 360000;   // 6 minutes: well past the 3:10 and 3:59 seen so far
const unsigned long HULL_GAP_MS = 20000;

void setup() {
  Serial.begin(115200);
  for (uint8_t p : {LED_RED, LED_GREEN, LED_BLUE}) { pinMode(p, OUTPUT); digitalWrite(p, HIGH); }   // RGB LED off (active-low)
  for (uint8_t p : HULL_PINS) { pinMode(p, OUTPUT); digitalWrite(p, LOW); }
  for (uint8_t p : OTHER_PINS) { pinMode(p, OUTPUT); digitalWrite(p, LOW); }
  for (uint8_t p : ENG_PINS) { pinMode(p, OUTPUT); digitalWrite(p, HIGH); }
  pinMode(BRIDGE_PIN, OUTPUT);
  digitalWrite(BRIDGE_PIN, HIGH);
}

void loop() {
  static unsigned long lastLog = 0;
  static uint8_t hullOn = 0;
  unsigned long t = millis();
  if (hullOn < sizeof(HULL_PINS) && t >= HULL_START_MS + hullOn * HULL_GAP_MS) {
    digitalWrite(HULL_PINS[hullOn], HIGH);
    Serial.printf("%lu:%02lu  HULL %u on\n", t / 60000, t / 1000 % 60, hullOn + 1);
    hullOn++;
  }
  if (t - lastLog >= 10000) {
    lastLog = t;
    // On the ESP32, OUTPUT mode leaves the input buffer on, so this reads the real pin level
    Serial.printf("%lu:%02lu  D10 pad %s\n", t / 60000, t / 1000 % 60, digitalRead(BRIDGE_PIN) ? "HIGH" : "LOW");
  }
}

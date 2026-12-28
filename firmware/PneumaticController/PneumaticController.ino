#include <Arduino.h>
#include <cstdio>
#include <initializer_list>
#include "controller.h"
#include "pins.h"

using namespace pneumatic;
Controller controller;

// The fixed ring is serviced only when the RP2040 CDC TX FIFO has space.
static char tx[2048];
static size_t txRead, txLength;
static char line[48];
static size_t used;
static bool invalidLine;
static uint32_t lastKick, cycleReported;

static void drive(Outputs out) {
  if (!out.pilot) digitalWrite(pins::PILOT_REQ, LOW);
  if (!out.air) digitalWrite(pins::AIR_REQ, LOW);
  digitalWrite(pins::ARM_REQ, out.arm);
  if (out.air) digitalWrite(pins::AIR_REQ, HIGH);
  if (out.pilot) digitalWrite(pins::PILOT_REQ, HIGH);
}

static bool enqueue(const char* data, size_t size) {
  if (size > sizeof(tx) - txLength) return false;
  for (size_t i = 0; i < size; ++i) tx[(txRead + txLength + i) % sizeof(tx)] = data[i];
  txLength += size;
  return true;
}

static void serviceTx() {
  if (!txLength) return;
  size_t chunk = txLength;
  const size_t contiguous = sizeof(tx) - txRead;
  if (chunk > contiguous) chunk = contiguous;
  const int available = Serial.availableForWrite();
  if (available <= 0) return;
  if (chunk > static_cast<size_t>(available)) chunk = available;
  const size_t sent = Serial.write(reinterpret_cast<const uint8_t*>(&tx[txRead]), chunk);
  txRead = (txRead + sent) % sizeof(tx);
  txLength -= sent;
}

static uint16_t milliamps(int adc) {
  // 3.3 V / 4095 counts and 909 ohms × Icoil/500. Calibrate on the bench.
  return static_cast<uint16_t>((adc * 1650000L) / (4095L * 909L));
}

static const char* timeField(const EventTime& t, char (&buf)[12]) {
  if (!t.present) return "null";
  snprintf(buf, sizeof(buf), "%lu", static_cast<unsigned long>(t.ms));
  return buf;
}

static bool sendCycle(const Cycle& cycle) {
  char msg[376], a[12], b[12], c[12], d[12], e[12], f[12];
  const int size = snprintf(msg, sizeof(msg),
    "{\"cycle\":%lu,\"requested_ms\":%lu,\"air_on\":%s,\"pressure_ok\":%s,\"pilot_on\":%s,"
    "\"pilot_off\":%s,\"pressure_loss\":%s,\"air_off\":%s,\"result\":\"%s\",\"fault\":\"%s\"}\n",
    static_cast<unsigned long>(cycle.id), static_cast<unsigned long>(cycle.durationMs),
    timeField(cycle.airOn,a), timeField(cycle.pressureOk,b), timeField(cycle.pilotOn,c),
    timeField(cycle.pilotOff,d), timeField(cycle.pressureLoss,e), timeField(cycle.airOff,f),
    label(cycle.result), label(cycle.fault));
  return size > 0 && static_cast<size_t>(size) < sizeof(msg) && enqueue(msg, size);
}

static bool sendReply(const ParseResult& request, Result result) {
  const auto& in = controller.inputs();
  const auto out = controller.outputs();
  char msg[377];
  const int size = snprintf(msg, sizeof(msg),
    "{\"id\":%lu,\"result\":\"%s\",\"state\":\"%s\",\"fault\":\"%s\","
    "\"usb_session\":%u,\"logic_usb_ok\":%u,\"valve_ok\":%u,\"watchdog_ok\":%u,\"pressure_contact\":%u,"
    "\"air_requested\":%u,\"pilot_requested\":%u,\"air_ma\":%u,\"pilot_ma\":%u,\"last_id_event\":%lu}\n",
    static_cast<unsigned long>(request.request.id), label(result), label(controller.state()),
    label(controller.fault()), in.usb, in.logic, in.valve, in.watchdog, in.pressure,
    out.air, out.pilot, in.airMa, in.pilotMa, static_cast<unsigned long>(controller.lastCycle().id));
  return size > 0 && static_cast<size_t>(size) < sizeof(msg) && enqueue(msg, size);
}

static void processLine() {
  const auto parsed = invalidLine ? ParseResult{{}, Result::BadSyntax} : parse(line);
  const auto now = millis();
  if (parsed.result == Result::Ok && parsed.request.command == Command::Spray &&
      cycleReported != controller.cycleSequence()) {
    // Preserve the previous accepted cycle until its record is queued.
    if (sendCycle(controller.lastCycle())) cycleReported = controller.cycleSequence();
    else controller.trip(Fault::LinkBackpressure, now);
  }
  const auto result = parsed.result == Result::Ok ? controller.handle(parsed.request, now) : parsed.result;
  drive(controller.outputs());
  bool queued = sendReply(parsed, result);
  if (parsed.request.command == Command::Spray && result != Result::Ok) {
    Cycle rejected{};
    rejected.id = parsed.request.id;
    rejected.durationMs = parsed.request.durationMs;
    rejected.result = Completion::Rejected;
    rejected.fault = controller.fault();
    queued = sendCycle(rejected) && queued;
  }
  if (parsed.request.command == Command::Status && result == Result::Ok && controller.lastCycle().id != 0)
    queued = sendCycle(controller.lastCycle()) && queued;
  if (!queued && controller.outputs().arm) {
    controller.trip(Fault::LinkBackpressure, now);
    drive(controller.outputs());
  }
}

void setup() {
  for (int pin : {pins::ARM_REQ, pins::AIR_REQ, pins::PILOT_REQ, pins::WD_KICK}) {
    digitalWrite(pin, LOW);
    pinMode(pin, OUTPUT);
  }
  for (int pin : {pins::PRESS_OK, pins::VALVE_OK, pins::WD_OK, pins::RUN_Q, pins::USB_OK}) pinMode(pin, INPUT);
  analogReadResolution(12);
  Serial.begin(115200);
  digitalWrite(pins::WD_KICK, HIGH);
}

void loop() {
  const uint32_t now = millis();
  const bool linked = static_cast<bool>(Serial);
  const int airAdc = analogRead(pins::AIR_ADC);
  const int pilotAdc = analogRead(pins::PILOT_ADC);
  controller.tick(now, {linked, digitalRead(pins::USB_OK) != 0, digitalRead(pins::VALVE_OK) != 0,
    digitalRead(pins::WD_OK) != 0, digitalRead(pins::PRESS_OK) != 0, digitalRead(pins::RUN_Q) != 0,
    milliamps(airAdc), milliamps(pilotAdc), airAdc >= 3050, pilotAdc >= 3050});
  drive(controller.outputs());

  if (static_cast<uint32_t>(now - lastKick) >= 50) {
    digitalWrite(pins::WD_KICK, LOW);
    delayMicroseconds(2);
    digitalWrite(pins::WD_KICK, HIGH);
    lastKick = now;
  }

  if (!linked) {
    used = txRead = txLength = 0;
    invalidLine = false;
    return;
  }
  serviceTx();
  // Report the completed cycle before accepting a subsequent spray.
  if (cycleReported != controller.cycleSequence() && sendCycle(controller.lastCycle()))
    cycleReported = controller.cycleSequence();

  for (unsigned i = 0; i < 24 && Serial.available() > 0; ++i) {
    const int c = Serial.read();
    if (c < 0) break;
    if (c == '\n') {
      if (used && line[used - 1] == '\r') --used;
      line[used] = 0;
      processLine();
      used = 0;
      invalidLine = false;
      // Only one command per loop so fresh interlocks are sampled before the next.
      break;
    }
    if (used == sizeof(line) - 1 || c == 0 || c > 127) invalidLine = true;
    else if (!invalidLine) line[used++] = static_cast<char>(c);
  }
}

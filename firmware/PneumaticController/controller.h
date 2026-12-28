#pragma once
#include <stdint.h>

namespace pneumatic {

enum class State { Idle, Armed, Dry, Preflow, Spray, Postflow, Fault };
enum class Fault { None, UsbLost, LogicBad, ValveBad, Watchdog, HardwareInterlock,
                   PressureStuck, PressureTimeout, PressureLost, AirCurrent, PilotCurrent,
                   HostTimeout, LinkBackpressure };
enum class Command { Status, Arm, Heartbeat, Puff, Spray, Stop, ClearFault };
enum class Result { Ok, Busy, NotArmed, Interlock, StaleId, StaleIdStopped, BadSyntax, BadDuration };
enum class Completion { None, InProgress, Complete, Stopped, Faulted, Rejected };

struct Inputs {
  bool usb, logic, valve, watchdog, pressure, runLatched;
  uint16_t airMa, pilotMa;
  bool airDriverFault, pilotDriverFault;
};
struct Outputs { bool arm, air, pilot; };
struct EventTime {
  bool present = false;
  uint32_t ms = 0;
  void set(uint32_t now) { present = true; ms = now; }
};
struct Cycle {
  uint32_t id = 0, durationMs = 0;
  Completion result = Completion::None;
  Fault fault = Fault::None;
  EventTime airOn, pressureOk, pilotOn, pilotOff, pressureLoss, airOff;
};
struct Request {
  Command command = Command::Status;
  uint32_t id = 0, durationMs = 0;
};
struct ParseResult { Request request; Result result; };

ParseResult parse(const char* line);

class Controller {
 public:
  static constexpr uint32_t heartbeatMs = 300;
  static constexpr uint32_t maxPulseMs = 2000;
  static constexpr uint32_t preflowMs = 100;
  static constexpr uint32_t pressureStableMs = 30;
  static constexpr uint32_t pressureTimeoutMs = 500;
  static constexpr uint32_t postflowMs = 100;
  static constexpr uint32_t ventStableMs = 100;
  static constexpr uint32_t ventTimeoutMs = 600;

  void tick(uint32_t now, const Inputs& inputs);
  Result handle(const Request& request, uint32_t now);
  void trip(Fault why, uint32_t now);

  State state() const { return state_; }
  Fault fault() const { return fault_; }
  Outputs outputs() const { return outputs_; }
  const Inputs& inputs() const { return inputs_; }
  const Cycle& lastCycle() const { return cycle_; }
  uint32_t cycleSequence() const { return cycleSequence_; }

 private:
  void shutOff(uint32_t now, Completion result);
  void start(uint32_t now, uint32_t duration, bool spray, uint32_t id);
  bool active() const { return outputs_.air; }
  bool heartbeatFresh(uint32_t now) const;
  bool vented(uint32_t now) const;
  bool inputsValid() const;

  State state_ = State::Idle;
  Fault fault_ = Fault::None;
  Inputs inputs_{};
  Outputs outputs_{};
  Cycle cycle_{};
  uint32_t lastId_ = 0, lastHeartbeat_ = 0, stageStart_ = 0, airStarted_ = 0;
  uint32_t pressureSince_ = 0, ventSince_ = 0, lastAirOff_ = 0, armAt_ = 0;
  uint32_t duration_ = 0, cycleSequence_ = 0;
  bool seenHeartbeat_ = false, pressureTracking_ = false, ventTracking_ = false;
  bool armedClocked_ = false, sawAir_ = false;
};

const char* label(State);
const char* label(Fault);
const char* label(Result);
const char* label(Completion);
}

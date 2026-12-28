#include "controller.h"
#include <limits.h>
#include <string.h>

namespace pneumatic {
namespace {
bool elapsed(uint32_t now, uint32_t start, uint32_t interval) {
  return static_cast<uint32_t>(now - start) >= interval;
}
bool number(const char* begin, const char* end, uint32_t& out) {
  if (begin == end) return false;
  uint32_t n = 0;
  for (auto p = begin; p != end; ++p) {
    if (*p < '0' || *p > '9') return false;
    const auto digit = static_cast<uint32_t>(*p - '0');
    if (n > (UINT32_MAX - digit) / 10u) return false;
    n = n * 10u + digit;
  }
  out = n;
  return true;
}
}

ParseResult parse(const char* line) {
  ParseResult parsed{{}, Result::BadSyntax};
  const auto separator = strchr(line, ' ');
  if (!separator || !number(line, separator, parsed.request.id) || parsed.request.id == 0) return parsed;
  const char* word = separator + 1;
  const char* argument = strchr(word, ' ');
  const char* end = argument ? argument : word + strlen(word);
  struct Keyword { const char* word; Command command; bool duration; };
  static constexpr Keyword words[]{
    {"STATUS", Command::Status, false}, {"ARM", Command::Arm, false},
    {"HEARTBEAT", Command::Heartbeat, false}, {"PUFF", Command::Puff, true},
    {"SPRAY", Command::Spray, true}, {"STOP", Command::Stop, false},
    {"CLEAR_FAULT", Command::ClearFault, false}
  };
  for (const auto& entry : words) {
    if (strlen(entry.word) != static_cast<size_t>(end - word) ||
        strncmp(entry.word, word, static_cast<size_t>(end - word)) != 0) continue;
    parsed.request.command = entry.command;
    if (entry.duration) {
      if (!argument || !number(argument + 1, argument + strlen(argument), parsed.request.durationMs) ||
          parsed.request.durationMs == 0 || parsed.request.durationMs > Controller::maxPulseMs) {
        parsed.result = Result::BadDuration;
        return parsed;
      }
    } else if (argument) {
      return parsed;
    }
    parsed.result = Result::Ok;
    return parsed;
  }
  return parsed;
}

bool Controller::inputsValid() const {
  return inputs_.usb && inputs_.logic && inputs_.valve && inputs_.watchdog;
}
bool Controller::heartbeatFresh(uint32_t now) const {
  return seenHeartbeat_ && !elapsed(now, lastHeartbeat_, heartbeatMs);
}
bool Controller::vented(uint32_t now) const {
  return ventTracking_ && elapsed(now, ventSince_, ventStableMs);
}

void Controller::shutOff(uint32_t now, Completion result) {
  if (outputs_.air) {
    lastAirOff_ = now;
    sawAir_ = true;
  }
  if (cycle_.result == Completion::InProgress) {
    if (outputs_.pilot) cycle_.pilotOff.set(now);
    if (outputs_.air) cycle_.airOff.set(now);
    cycle_.result = result;
    cycle_.fault = result == Completion::Faulted ? fault_ : Fault::None;
    ++cycleSequence_;
  }
  outputs_ = {};
  armedClocked_ = false;
  pressureTracking_ = false;
}

void Controller::trip(Fault why, uint32_t now) {
  if (state_ == State::Fault) return;
  fault_ = why;
  shutOff(now, Completion::Faulted);
  state_ = State::Fault;
  seenHeartbeat_ = false;
}

void Controller::tick(uint32_t now, const Inputs& inputs) {
  inputs_ = inputs;
  if (inputs_.pressure || outputs_.air) {
    ventTracking_ = false;
  } else if (!ventTracking_) {
    ventTracking_ = true;
    ventSince_ = now;
  }
  if (!inputs_.usb) seenHeartbeat_ = false;
  if (state_ == State::Fault) return;
  if (outputs_.arm) {
    if (!inputs_.usb) { trip(Fault::UsbLost, now); return; }
    if (!inputs_.logic) { trip(Fault::LogicBad, now); return; }
    if (!inputs_.valve) { trip(Fault::ValveBad, now); return; }
    if (!inputs_.watchdog) { trip(Fault::Watchdog, now); return; }
    if (state_ == State::Spray && !inputs_.pressure) {
      cycle_.pressureLoss.set(now);
      trip(Fault::PressureLost, now);
      return;
    }
    if (inputs_.runLatched) armedClocked_ = true;
    if (!inputs_.runLatched && (armedClocked_ || elapsed(now, armAt_, 10))) {
      trip(Fault::HardwareInterlock, now);
      return;
    }
    if (!heartbeatFresh(now)) { trip(Fault::HostTimeout, now); return; }
    if (outputs_.air && (inputs_.airDriverFault ||
        (elapsed(now, airStarted_, 30) && (inputs_.airMa < 75 || inputs_.airMa > 900)))) {
      trip(Fault::AirCurrent, now);
      return;
    }
    if (outputs_.pilot && (inputs_.pilotDriverFault ||
        (elapsed(now, stageStart_, 30) && (inputs_.pilotMa < 75 || inputs_.pilotMa > 900)))) {
      trip(Fault::PilotCurrent, now);
      return;
    }
  }

  switch (state_) {
    case State::Armed:
      if (inputs_.pressure && (!sawAir_ || elapsed(now, lastAirOff_, ventTimeoutMs))) {
        trip(Fault::PressureStuck, now);
      }
      break;
    case State::Dry:
      if (elapsed(now, stageStart_, duration_)) {
        shutOff(now, Completion::Complete);
        state_ = State::Idle;
      }
      break;
    case State::Preflow:
      if (elapsed(now, stageStart_, pressureTimeoutMs)) {
        trip(Fault::PressureTimeout, now);
        break;
      }
      if (!inputs_.pressure) {
        pressureTracking_ = false;
        break;
      }
      if (!pressureTracking_) {
        pressureTracking_ = true;
        pressureSince_ = now;
      }
      if (!cycle_.pressureOk.present && elapsed(now, pressureSince_, pressureStableMs)) cycle_.pressureOk.set(now);
      if (armedClocked_ && elapsed(now, pressureSince_, pressureStableMs) &&
          elapsed(now, stageStart_, preflowMs)) {
        state_ = State::Spray;
        stageStart_ = now;
        cycle_.pilotOn.set(now);
        outputs_.pilot = true;
      }
      break;
    case State::Spray:
      if (elapsed(now, stageStart_, duration_)) {
        outputs_.pilot = false;
        cycle_.pilotOff.set(now);
        state_ = State::Postflow;
        stageStart_ = now;
      }
      break;
    case State::Postflow:
      if (!inputs_.pressure && !cycle_.pressureLoss.present) cycle_.pressureLoss.set(now);
      if (elapsed(now, stageStart_, postflowMs)) {
        shutOff(now, Completion::Complete);
        state_ = State::Idle;
      }
      break;
    default: break;
  }
  if (state_ == State::Idle && sawAir_ && inputs_.pressure && elapsed(now, lastAirOff_, ventTimeoutMs))
    trip(Fault::PressureStuck, now);
}

void Controller::start(uint32_t now, uint32_t duration, bool spray, uint32_t id) {
  duration_ = duration;
  stageStart_ = airStarted_ = now;
  ventTracking_ = pressureTracking_ = false;
  outputs_.air = true;
  state_ = spray ? State::Preflow : State::Dry;
  if (spray) {
    cycle_ = {};
    cycle_.id = id;
    cycle_.durationMs = duration;
    cycle_.result = Completion::InProgress;
    cycle_.airOn.set(now);
  }
}

Result Controller::handle(const Request& r, uint32_t now) {
  const bool stale = r.id == 0 || r.id <= lastId_;
  if (!stale) lastId_ = r.id;
  if (r.command == Command::Stop) {
    shutOff(now, Completion::Stopped);
    if (state_ != State::Fault) state_ = State::Idle;
    seenHeartbeat_ = false;
    return stale ? Result::StaleIdStopped : Result::Ok;
  }
  if (stale) return Result::StaleId;
  switch (r.command) {
    case Command::Status:
      return Result::Ok;
    case Command::Heartbeat:
      if (!inputs_.usb) return Result::Interlock;
      lastHeartbeat_ = now;
      seenHeartbeat_ = true;
      return Result::Ok;
    case Command::Arm:
      if (active() || state_ == State::Armed) return Result::Busy;
      if (state_ == State::Fault || !inputsValid() || !heartbeatFresh(now)) return Result::Interlock;
      if (inputs_.pressure && (!sawAir_ || elapsed(now, lastAirOff_, ventTimeoutMs)))
        trip(Fault::PressureStuck, now);
      if (!vented(now) || state_ == State::Fault) return Result::Interlock;
      // RUN_Q can stay high after a normal cycle or STOP. The separate
      // ARM_REQ gate is low while disarmed and this request provides a fresh edge.
      outputs_.arm = true;
      armAt_ = now;
      armedClocked_ = false;
      state_ = State::Armed;
      return Result::Ok;
    case Command::ClearFault:
      if (outputs_.arm) return Result::Busy;
      if (!inputsValid() || !vented(now)) return Result::Interlock;
      state_ = State::Idle;
      fault_ = Fault::None;
      seenHeartbeat_ = false;
      return Result::Ok;
    case Command::Puff:
    case Command::Spray:
      if (active()) return Result::Busy;
      if (state_ != State::Armed) return Result::NotArmed;
      if (!inputsValid() || !armedClocked_ || !vented(now)) return Result::Interlock;
      if (r.durationMs == 0 || r.durationMs > maxPulseMs) return Result::BadDuration;
      start(now, r.durationMs, r.command == Command::Spray, r.id);
      return Result::Ok;
    case Command::Stop:
      return Result::Ok;
  }
  return Result::BadSyntax;
}

const char* label(State v) {
  switch (v) {
    case State::Idle: return "idle"; case State::Armed: return "armed";
    case State::Dry: return "dry"; case State::Preflow: return "preflow";
    case State::Spray: return "spray"; case State::Postflow: return "postflow";
    case State::Fault: return "fault";
  }
  return "unknown";
}
const char* label(Fault v) {
  switch (v) {
    case Fault::None: return "none"; case Fault::UsbLost: return "usb_lost";
    case Fault::LogicBad: return "logic_bad"; case Fault::ValveBad: return "valve_bad";
    case Fault::Watchdog: return "watchdog"; case Fault::HardwareInterlock: return "hardware_interlock";
    case Fault::PressureStuck: return "pressure_stuck"; case Fault::PressureTimeout: return "pressure_timeout";
    case Fault::PressureLost: return "pressure_lost"; case Fault::AirCurrent: return "air_current";
    case Fault::PilotCurrent: return "pilot_current"; case Fault::HostTimeout: return "host_timeout";
    case Fault::LinkBackpressure: return "link_backpressure";
  }
  return "unknown";
}
const char* label(Result v) {
  switch (v) {
    case Result::Ok: return "ok"; case Result::Busy: return "busy"; case Result::NotArmed: return "not_armed";
    case Result::Interlock: return "interlock"; case Result::StaleId: return "stale_id";
    case Result::StaleIdStopped: return "stale_id_stopped"; case Result::BadSyntax: return "bad_syntax";
    case Result::BadDuration: return "bad_duration";
  }
  return "unknown";
}
const char* label(Completion v) {
  switch (v) {
    case Completion::None: return "none"; case Completion::InProgress: return "in_progress";
    case Completion::Complete: return "complete"; case Completion::Stopped: return "stopped";
    case Completion::Faulted: return "faulted"; case Completion::Rejected: return "rejected";
  }
  return "unknown";
}
}

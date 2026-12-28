#include "../PneumaticController/controller.h"
#include <cassert>
#include <cstdio>
#include <cstdint>
#include <initializer_list>
using namespace pneumatic;

struct Rig {
  Controller controller;
  Inputs in{true,true,true,true,false,false,220,210,false,false};
  uint32_t now = 0, id = 0, lastBeat = 0;
  bool followLatch = true;
  bool priorArm = false;

  Result command(Command type, uint32_t ms = 0) {
    return controller.handle({type,++id,ms}, now);
  }
  void sample() {
    const auto requested = controller.outputs();
    if (followLatch) {
      const bool airEnabled = requested.arm && in.runLatched && requested.air;
      const bool pilotInterlock = !requested.pilot || (airEnabled && in.pressure);
      if (!in.logic || !in.valve || !in.watchdog || !pilotInterlock) in.runLatched = false;
      else if (requested.arm && !priorArm) in.runLatched = true;
    }
    priorArm = requested.arm;
    controller.tick(now, in);
    const auto actual = controller.outputs();
    assert(!actual.pilot || (actual.air && actual.arm && in.pressure));
    if (controller.state() == State::Fault) assert(!actual.air && !actual.pilot && !actual.arm);
  }
  void advance(uint32_t ms, bool heartbeat = true) {
    for (uint32_t k = 0; k < ms; ++k) {
      ++now;
      sample();
      if (heartbeat && now - lastBeat >= 100) {
        command(Command::Heartbeat);
        lastBeat = now;
      }
    }
  }
  void arm() {
    sample();
    advance(101);
    assert(command(Command::Heartbeat) == Result::Ok);
    lastBeat = now;
    assert(command(Command::Arm) == Result::Ok);
    sample();
    assert(controller.state() == State::Armed);
  }
  uint32_t spray(uint32_t ms = 200, uint32_t pressureDelay = 12) {
    arm();
    assert(command(Command::Spray, ms) == Result::Ok);
    const auto cycleStart = now;
    advance(pressureDelay);
    in.pressure = true;
    advance(100 - pressureDelay);
    assert(controller.state() == State::Spray);
    return cycleStart;
  }
};

int main() {
  // Strict command framing, timings, parser overflow and replay.
  assert(parse("4294967296 STOP").result == Result::BadSyntax);
  assert(parse("1 SPRAY 4294967296").result == Result::BadDuration);
  assert(parse("1 SPRAY -1").result == Result::BadDuration);
  assert(parse("1 PUFF 0").result == Result::BadDuration);
  assert(parse("1 PUFF 2001").result == Result::BadDuration);
  assert(parse("1 PUFF 2000").result == Result::Ok);
  assert(parse("1 ARM extra").result == Result::BadSyntax);
  assert(parse("1  STOP").result == Result::BadSyntax);
  assert(parse("0 STOP").result == Result::BadSyntax);
  {
    Rig r;
    r.sample();
    assert(r.command(Command::Status) == Result::Ok);
    assert(r.command(Command::Spray, 120) == Result::NotArmed);
    assert(r.command(Command::Arm) == Result::Interlock);
    assert(r.controller.handle({Command::Heartbeat,r.id,0}, r.now) == Result::StaleId);
    r.arm();
    assert(r.command(Command::Puff, 100) == Result::Ok);
    assert(r.command(Command::Spray, 100) == Result::Busy);
    r.advance(99);
    assert(r.controller.state() == State::Dry && !r.controller.outputs().pilot);
    r.advance(1);
    assert(r.controller.state() == State::Idle && !r.controller.outputs().air);
    r.advance(101);
    assert(r.in.runLatched);
    assert(r.command(Command::Arm) == Result::Ok);
    r.sample();
    assert(r.command(Command::Puff, 50) == Result::Ok);
  }
  {
    Rig r;
    const auto start = r.spray(50);
    assert(r.controller.lastCycle().pressureOk.ms == start + 43);
    assert(r.controller.lastCycle().pilotOn.ms == start + 100);
    r.advance(49);
    assert(r.controller.outputs().pilot);
    r.advance(1);
    assert(r.controller.state() == State::Postflow && !r.controller.outputs().pilot && r.controller.outputs().air);
    r.advance(99);
    assert(r.controller.outputs().air);
    r.advance(1);
    const Cycle& c = r.controller.lastCycle();
    assert(c.result == Completion::Complete && c.pilotOff.ms == start + 150 && c.airOff.ms == start + 250);
    assert(!c.pressureLoss.present && r.controller.state() == State::Idle);
    assert(r.command(Command::Arm) == Result::Interlock);
    r.in.pressure = false;
    r.advance(101);
    assert(r.command(Command::Arm) == Result::Ok);
  }
  {
    Rig r;
    const auto start = r.spray(50);
    r.advance(50);
    assert(r.controller.state() == State::Postflow);
    r.in.pressure = false;
    r.advance(1);
    assert(r.controller.lastCycle().pressureLoss.ms == start + 151);
    r.advance(99);
    assert(r.controller.lastCycle().result == Completion::Complete);
  }
  {
    Rig r;
    r.arm();
    assert(r.command(Command::Spray, 100) == Result::Ok);
    r.advance(500);
    assert(r.controller.fault() == Fault::PressureTimeout);
    assert(!r.controller.lastCycle().pilotOn.present);
  }
  {
    Rig r;
    r.in.pressure = true;
    r.advance(150);
    assert(r.command(Command::Arm) == Result::Interlock);
    assert(r.controller.fault() == Fault::PressureStuck);
    assert(r.command(Command::ClearFault) == Result::Interlock);
    r.in.pressure = false;
    r.advance(101);
    assert(r.command(Command::ClearFault) == Result::Ok);
    assert(r.command(Command::Arm) == Result::Interlock);
  }
  {
    Rig r;
    r.spray();
    r.in.pressure = false;
    r.advance(1);
    assert(r.controller.fault() == Fault::PressureLost);
    assert(r.controller.lastCycle().pressureLoss.ms == r.now);
    assert(r.controller.lastCycle().pilotOff.ms == r.now);
    assert(r.controller.lastCycle().airOff.ms == r.now);
    assert(r.controller.lastCycle().result == Completion::Faulted);
  }
  {
    Rig r;
    r.spray(500);
    r.advance(300 - (r.now-r.lastBeat), false);
    assert(r.controller.fault() == Fault::HostTimeout);
  }
  struct FaultInjection { bool Inputs::*flag; Fault reason; };
  for (const auto inject : {FaultInjection{&Inputs::usb,Fault::UsbLost},
       {&Inputs::logic,Fault::LogicBad}, {&Inputs::valve,Fault::ValveBad},
       {&Inputs::watchdog,Fault::Watchdog}, {&Inputs::runLatched,Fault::HardwareInterlock}}) {
    Rig r;
    r.spray();
    r.followLatch = false;
    r.in.*(inject.flag) = false;
    r.advance(1);
    assert(r.controller.fault() == inject.reason);
    r.followLatch = true;
    r.in.*(inject.flag) = true;
    r.in.pressure = false;
    r.advance(150);
    assert(r.controller.state() == State::Fault);
    assert(r.command(Command::Arm) == Result::Interlock);
    assert(r.command(Command::ClearFault) == Result::Ok);
    assert(r.command(Command::Heartbeat) == Result::Ok);
    assert(r.command(Command::Arm) == Result::Ok);
  }
  {
    Rig r;
    r.spray();
    r.in.pilotDriverFault = true;
    r.advance(1);
    assert(r.controller.fault() == Fault::PilotCurrent);
  }
  {
    Rig r;
    r.arm();
    assert(r.command(Command::Puff, 100) == Result::Ok);
    r.in.airMa = 0;
    r.advance(30);
    assert(r.controller.fault() == Fault::AirCurrent);
  }
  for (State stopState : {State::Idle, State::Armed, State::Dry, State::Preflow, State::Spray,
                         State::Postflow, State::Fault}) {
    Rig r;
    if (stopState == State::Armed) r.arm();
    if (stopState == State::Dry || stopState == State::Preflow) {
      r.arm();
      r.command(stopState == State::Dry ? Command::Puff : Command::Spray, 50);
    }
    if (stopState == State::Spray || stopState == State::Postflow) r.spray(50);
    if (stopState == State::Postflow) r.advance(50);
    if (stopState == State::Fault) r.controller.trip(Fault::ValveBad, r.now);
    assert(r.controller.state() == stopState);
    assert(r.controller.handle({Command::Stop,r.id,0}, r.now) == Result::StaleIdStopped);
    assert(!r.controller.outputs().air && !r.controller.outputs().pilot);
    assert(r.controller.state() == (stopState == State::Fault ? State::Fault : State::Idle));
  }
  {
    Rig r;
    r.now = UINT32_MAX - 170;
    const auto beforeWrap = r.spray(60);
    r.advance(160);
    assert(r.controller.lastCycle().airOff.ms == beforeWrap + 260u);
    assert(r.controller.state() == State::Idle);
  }
  puts("Firmware fake-clock tests passed");
}

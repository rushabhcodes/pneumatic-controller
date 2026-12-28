#pragma once

// RP2040 GPIO numbers on the P0.2 board.
namespace pneumatic::pins {
constexpr int ARM_REQ = 12;
constexpr int AIR_REQ = 13;
constexpr int PILOT_REQ = 14;
constexpr int WD_KICK = 15;
constexpr int USB_OK = 16;
constexpr int VALVE_OK = 17;
constexpr int WD_OK = 18;
constexpr int PRESS_OK = 19;
constexpr int RUN_Q = 20;
constexpr int AIR_ADC = 26;
constexpr int PILOT_ADC = 27;
}

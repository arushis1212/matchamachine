#pragma once
// Serial messages for the TMC2209 stepper drivers on the control board: build, check and interpret them.
// No hardware access here, so every byte can be tested on a computer.

#include <array>
#include <cstdint>
#include <optional>

namespace matcha {

enum class TmcRegister : std::uint8_t {
  Gconf = 0x00,
  Ifcnt = 0x02,  // counts accepted writes: the proof that a write arrived
  Ioin = 0x06,
  IholdIrun = 0x10,
  Tpowerdown = 0x11,
  Chopconf = 0x6C,
  DrvStatus = 0x6F,
};

using TmcRequest = std::array<std::uint8_t, 4>;
using TmcMessage = std::array<std::uint8_t, 8>;

TmcRequest tmcReadRequest(std::uint8_t address, TmcRegister reg);
TmcMessage tmcWrite(std::uint8_t address, TmcRegister reg, std::uint32_t value);
TmcMessage tmcReply(TmcRegister reg, std::uint32_t value);  // what the chip sends back; used by the simulator
std::optional<std::uint32_t> tmcParseReply(const TmcMessage& reply, TmcRegister expected);

struct TmcCurrent {
  std::uint8_t scale;     // 0..31
  bool isLowRange;        // the chip's more precise 0.18 V sense range
};
TmcCurrent tmcCurrentFor(int milliampsRms);
double tmcMilliampsRms(const TmcCurrent& setting);

enum class TmcFault : std::uint8_t { None, TooHot, ShortCircuit };
TmcFault tmcFault(std::uint32_t drvStatus);

}  // namespace matcha

#include "core/tmc2209.h"

#include <algorithm>
#include <cmath>
#include <cstddef>

namespace matcha {

namespace {
constexpr std::uint8_t SYNC = 0x05;
constexpr std::uint8_t WRITE_BIT = 0x80;
constexpr std::uint8_t HOST_ADDRESS = 0xFF;

constexpr double SENSE_OHMS = 0.11 + 0.02;  // assumed sense resistor plus internal resistance
constexpr double HIGH_RANGE_VOLTS = 0.325;
constexpr double LOW_RANGE_VOLTS = 0.180;
constexpr double SQRT2 = 1.41421356237;

constexpr std::uint32_t STATUS_TOO_HOT = 1U << 1;
constexpr std::uint32_t STATUS_SHORTS = 0xFU << 2;

// CRC-8, polynomial 0x07, each byte taken least significant bit first (TMC2209 datasheet, section 4.2).
template <std::size_t N>
std::uint8_t checksum(const std::array<std::uint8_t, N>& message) {
  unsigned crc = 0;
  for (std::size_t i = 0; i + 1 < N; ++i) {
    for (unsigned bit = 0; bit < 8; ++bit) {
      const unsigned incoming = (static_cast<unsigned>(message[i]) >> bit) & 1U;
      const bool shouldFold = (((crc >> 7) & 1U) ^ incoming) != 0;
      crc = ((crc << 1) ^ (shouldFold ? 0x07U : 0U)) & 0xFFU;
    }
  }
  return static_cast<std::uint8_t>(crc);
}

TmcMessage withChecksum(std::uint8_t address, std::uint8_t reg, std::uint32_t value) {
  TmcMessage message{SYNC, address, reg,
                     static_cast<std::uint8_t>(value >> 24), static_cast<std::uint8_t>(value >> 16),
                     static_cast<std::uint8_t>(value >> 8), static_cast<std::uint8_t>(value), 0};
  message.back() = checksum(message);
  return message;
}

double scaleFor(int milliampsRms, double rangeVolts) {
  return 32.0 * SQRT2 * (milliampsRms / 1000.0) * SENSE_OHMS / rangeVolts - 1.0;
}
}  // namespace

TmcRequest tmcReadRequest(std::uint8_t address, TmcRegister reg) {
  TmcRequest request{SYNC, address, static_cast<std::uint8_t>(reg), 0};
  request.back() = checksum(request);
  return request;
}

TmcMessage tmcWrite(std::uint8_t address, TmcRegister reg, std::uint32_t value) {
  return withChecksum(address, static_cast<std::uint8_t>(static_cast<std::uint8_t>(reg) | WRITE_BIT), value);
}

TmcMessage tmcReply(TmcRegister reg, std::uint32_t value) {
  return withChecksum(HOST_ADDRESS, static_cast<std::uint8_t>(reg), value);
}

std::optional<std::uint32_t> tmcParseReply(const TmcMessage& reply, TmcRegister expected) {
  const bool isIntact = reply[0] == SYNC && reply[1] == HOST_ADDRESS && reply.back() == checksum(reply);
  if (!isIntact || reply[2] != static_cast<std::uint8_t>(expected)) { return std::nullopt; }
  return (static_cast<std::uint32_t>(reply[3]) << 24) | (static_cast<std::uint32_t>(reply[4]) << 16) |
         (static_cast<std::uint32_t>(reply[5]) << 8) | static_cast<std::uint32_t>(reply[6]);
}

TmcCurrent tmcCurrentFor(int milliampsRms) {
  constexpr double MAX_SCALE = 31.0;
  const double low = scaleFor(milliampsRms, LOW_RANGE_VOLTS);
  const bool isLowRange = low <= MAX_SCALE;
  const double exact = isLowRange ? low : scaleFor(milliampsRms, HIGH_RANGE_VOLTS);
  // Round down within range. Even scale zero draws current. Disable below the minimum.
  return {static_cast<std::uint8_t>(std::floor(std::clamp(exact, 0.0, MAX_SCALE))), isLowRange};
}

double tmcMilliampsRms(const TmcCurrent& setting) {
  const double rangeVolts = setting.isLowRange ? LOW_RANGE_VOLTS : HIGH_RANGE_VOLTS;
  return 1000.0 * (setting.scale + 1) / 32.0 * rangeVolts / SENSE_OHMS / SQRT2;
}

TmcFault tmcFault(std::uint32_t drvStatus) {
  if ((drvStatus & STATUS_SHORTS) != 0) { return TmcFault::ShortCircuit; }
  if ((drvStatus & STATUS_TOO_HOT) != 0) { return TmcFault::TooHot; }
  return TmcFault::None;
}

}  // namespace matcha

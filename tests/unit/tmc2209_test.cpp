// Messages to the TMC2209 stepper drivers. A wrong checksum or current setting would leave a motor weak, hot or deaf.
#include "core/tmc2209.h"

#include "doctest/doctest.h"

using namespace matcha;

TEST_CASE("tmc2209: read requests agree with independently calculated checksums") {
  // Address zero. See docs/research/firmware-review.md for polynomial division.
  CHECK(tmcReadRequest(0, TmcRegister::Gconf) == std::array<std::uint8_t, 4>{0x05, 0x00, 0x00, 0x48});
  CHECK(tmcReadRequest(0, TmcRegister::Ifcnt) == std::array<std::uint8_t, 4>{0x05, 0x00, 0x02, 0x8F});
  CHECK(tmcReadRequest(0, TmcRegister::Ioin) == std::array<std::uint8_t, 4>{0x05, 0x00, 0x06, 0x6F});
}

TEST_CASE("tmc2209: a write sets the write bit and sends the value most significant byte first") {
  const auto message = tmcWrite(3, TmcRegister::IholdIrun, 0x00061F0AU);
  CHECK(message[0] == 0x05);
  CHECK(message[1] == 3);
  CHECK(message[2] == (0x10 | 0x80));
  CHECK(message[3] == 0x00);
  CHECK(message[4] == 0x06);
  CHECK(message[5] == 0x1F);
  CHECK(message[6] == 0x0A);
}

TEST_CASE("tmc2209: a reply is accepted only if it is intact and answers the question asked") {
  // Build a valid reply the way the chip does: sync, 0xFF for the host, register, four bytes, checksum.
  auto reply = tmcReply(TmcRegister::Ifcnt, 0x00000007U);
  CHECK(tmcParseReply(reply, TmcRegister::Ifcnt).value_or(0) == 7U);
  CHECK_FALSE(tmcParseReply(reply, TmcRegister::Gconf).has_value());
  for (std::size_t i = 0; i < reply.size(); ++i) {
    auto damaged = reply;
    damaged[i] = static_cast<std::uint8_t>(damaged[i] ^ 0x10);
    CAPTURE(i);
    CHECK_FALSE(tmcParseReply(damaged, TmcRegister::Ifcnt).has_value());
  }
}

TEST_CASE("tmc2209: motor current is never set above what was asked for") {
  for (int milliamps = 100; milliamps <= 1400; milliamps += 25) {
    CAPTURE(milliamps);
    const TmcCurrent setting = tmcCurrentFor(milliamps);
    CHECK(setting.scale <= 31);
    const double actual = tmcMilliampsRms(setting);
    CHECK(actual <= milliamps + 0.5);
    CHECK(actual >= milliamps * 0.85 - 40.0);  // and not uselessly far below it
  }
}

TEST_CASE("tmc2209: driver faults are told apart") {
  CHECK(tmcFault(0x00000000U) == TmcFault::None);
  CHECK(tmcFault(1U << 0) == TmcFault::None);  // pre-warning only
  CHECK(tmcFault(1U << 1) == TmcFault::TooHot);
  CHECK(tmcFault(1U << 2) == TmcFault::ShortCircuit);
  CHECK(tmcFault(1U << 5) == TmcFault::ShortCircuit);
}

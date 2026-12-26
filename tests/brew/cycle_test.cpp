#include "machine.h"
#include "doctest/doctest.h"

using matcha::Stage;

namespace {
void brew(sim::Machine& m) {
  while (m.control.stage < Stage::Done && m.ms < 430000) {
    sim::tick(m);
    const auto& d = m.control.out;
    // Check every step without logging millions of successful assertions.
    if (d.heat > 0 && (d.pump || d.valve || d.shutter || m.kettle.waterG < 60 || !m.hotClosed)) {
      FAIL("heating outside isolated full vessel");
    }
    if (d.valve && (!m.dryClosed || m.liftMm != 70 || !m.cupPresent)) { FAIL("pour interlock"); }
    if (d.rpm > 0 && (m.liftMm != 0 || m.deliveredG < 58 || d.lift != 0)) { FAIL("whisk interlock"); }
    if (d.lift && m.rpm > 5) { FAIL("lifting while turning"); }
  }
}
void checkResult(const sim::Machine& m) {
  CAPTURE(m.control.fault); CAPTURE(m.ms); CAPTURE(m.kettle.waterC);
  REQUIRE(m.control.stage == Stage::Done);
  CHECK(m.dispensedG + m.chargeG == doctest::Approx(6));
  CHECK(m.powderG + m.retainedG + m.pendingG == doctest::Approx(m.dispensedG));
  CHECK(m.powderG >= 1.9);
  CHECK(m.powderG <= 2.1);
  CHECK(m.deliveredG >= 58);
  CHECK(m.deliveredG <= 62);
  CHECK(m.minimumStreamC >= 78);
  CHECK(m.maximumStreamC <= 82);
  CHECK(m.peakWallC < 105);
  CHECK(m.liftMm == 70);
  CHECK(m.rpm < 5);
  CHECK(m.deliveredG + m.supplyG + m.kettle.waterG == doctest::Approx(120));
}
}  // namespace

TEST_CASE("one cold start visits every stage once and leaves no demand") {
  sim::Machine m{};
  unsigned changes = 0;
  while (m.control.stage < Stage::Done && m.ms < 430000) {
    const auto previous = m.control.stage;
    sim::tick(m);
    if (m.control.stage != previous) {
      ++changes;
      CHECK(static_cast<unsigned>(m.control.stage) == changes);
    }
  }
  checkResult(m);
  CHECK(changes == 15);
  CHECK(m.ms < 300000);
  CHECK(m.kettle.heatInJ > 24000);
  CHECK(m.kettle.heatInJ < 35000);
  CHECK(m.peakWaterC < 82);
  matcha::Inputs restart{};
  restart.start = true;
  CHECK(matcha::stepBrew(m.control, restart).stage == Stage::Done);
}

TEST_CASE("bounded variation in water, sensors, flows, supply power and speed") {
  for (unsigned mask = 0; mask < 64; ++mask) {
    CAPTURE(mask);
    sim::Settings s{};
    s.roomC = mask & 1 ? 25 : 17;
    s.inletC = mask & 2 ? 25 : 12;
    s.pumpGps = mask & 4 ? 1.6 : 1.2;
    s.valveGps = mask & 4 ? 7.2 : 4.8;
    s.powderGps = mask & 8 ? 0.62 : 0.35;
    s.motorGain = mask & 8 ? 1.1 : 0.9;
    s.thermal.heaterWatts = mask & 16 ? 212 : 188;
    s.probeBiasC = mask & 32 ? 0.4 : -0.4;
    s.lineLossC = mask & 32 ? 1.25 : 0.75;
    auto m = sim::create(s);
    m.seed += mask;
    brew(m);
    checkResult(m);
  }
}

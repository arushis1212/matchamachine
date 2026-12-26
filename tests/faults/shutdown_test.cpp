#include "machine.h"
#include "doctest/doctest.h"
#include <limits>

using matcha::Fault;
using matcha::Stage;
using sim::Failure;

namespace {
bool allOff(const matcha::Demands& d) {
  return d.auger == 0 && d.heat == 0 && d.rpm == 0 &&
         !d.shutter && !d.pump && !d.valve && d.lift == 0;
}
}  // namespace

TEST_CASE("individual plant failures latch a specific fault and withdraw all commands") {
  struct Case { Failure failure; Fault expected; };
  const Case cases[] = {
    {Failure::Guard, Fault::Interlock}, {Failure::NoCup, Fault::Cup}, {Failure::CupRemoved, Fault::Cup},
    {Failure::Leak, Fault::Interlock}, {Failure::EmptyTank, Fault::Supply}, {Failure::Bridge, Fault::Powder},
    {Failure::RunOn, Fault::Powder}, {Failure::ShutterOpen, Fault::Shutter}, {Failure::StuckOn, Fault::Heater},
    {Failure::NoHeat, Fault::Heater}, {Failure::OpenProbe, Fault::Sensor}, {Failure::ShortProbe, Fault::Sensor},
    {Failure::Detached, Fault::Heater}, {Failure::ScaleLost, Fault::Sensor}, {Failure::Dry, Fault::Dry},
    {Failure::Blocked, Fault::Delivery}, {Failure::ValveOpen, Fault::Valve}, {Failure::LiftJam, Fault::Lift},
    {Failure::Stall, Fault::Motor}, {Failure::Overspeed, Fault::Motor}, {Failure::Stop, Fault::Interlock},
    {Failure::ScaleRail, Fault::Sensor}, {Failure::HeaterWeak, Fault::Heater}, {Failure::Spill, Fault::Delivery}
  };
  for (const auto& item : cases) {
    auto m = sim::Machine{};
    m.failure = item.failure;
    while (m.control.stage < Stage::Done && m.ms < 430000) { sim::tick(m); }
    CAPTURE(item.failure); CAPTURE(m.ms); CAPTURE(m.control.stage); CAPTURE(m.control.fault);
    CHECK(m.control.stage == Stage::Fault);
    CHECK(m.control.fault == item.expected);
    CHECK(allOff(m.control.out));
    CHECK(m.isolated);
    if (item.failure == Failure::Leak) { CHECK(m.deliveredG > 5); }
    if (item.failure == Failure::Stop) { CHECK(m.rpm > 1200); }
    if (item.failure == Failure::Spill) { CHECK(m.spilledG > 55); }
    const double heat = m.kettle.heatInJ;
    for (int i = 0; i < 500; ++i) { sim::tick(m); }
    CHECK(m.kettle.heatInJ == heat);
    if (item.failure == Failure::ValveOpen) {
      CHECK(m.deliveredG > 75);  // a stuck valve keeps flowing, even with power removed
    }
    m.failure = Failure::None;
    m.ms = 0;
    sim::tick(m);
    CHECK(m.control.stage == Stage::Fault);
    CHECK(allOff(m.control.out));
  }
}

TEST_CASE("missing supervisor tick, invalid probe and open guard abort in the same update") {
  sim::Machine m{};
  for (int n = 0; n < 10000; ++n) { sim::tick(m); }
  REQUIRE(m.control.out.heat > 0);
  matcha::Inputs i{};
  i.ms = m.ms + 51;
  CHECK(matcha::stepBrew(m.control, i).fault == Fault::Time);
  i.ms = m.ms;
  CHECK(matcha::stepBrew(m.control, i).fault == Fault::Interlock);
  i.chainOk = i.cupPresent = i.probesOk = true;
  i.wallC = 50;
  i.waterC = std::numeric_limits<float>::quiet_NaN();
  CHECK(matcha::stepBrew(m.control, i).fault == Fault::Sensor);
  CHECK(allOff(matcha::stepBrew(m.control, i).out));
}

TEST_CASE("a forced-on switch cannot reheat the heel after completion") {
  sim::Machine m{};
  while (m.control.stage < Stage::Done && m.ms < 430000) { sim::tick(m); }
  REQUIRE(m.control.stage == Stage::Done);
  const double heat = m.kettle.heatInJ;
  m.failure = Failure::StuckOn;
  for (int i = 0; i < 500; ++i) { sim::tick(m); }
  CHECK(m.isolated);
  CHECK(m.kettle.heatInJ == heat);
}

TEST_CASE("a biased balance can pass its own check while missing true mass") {
  sim::Settings s{};
  s.doseDriftG = 0.15;
  auto m = sim::create(s);
  while (m.control.stage < Stage::Done && m.ms < 430000) { sim::tick(m); }
  REQUIRE(m.control.stage == Stage::Done);
  CHECK(m.control.dose > 1.90F);
  CHECK(m.powderG < 1.90);
}

TEST_CASE("closure feedback reflects the elapsed interval including the 250 ms boundary") {
  for (int ms : {240, 250, 260}) {
    sim::Settings s{};
    s.valveCloseS = ms / 1000.0;
    auto m = sim::create(s);
    while (m.control.stage < Stage::Done && m.ms < 430000) { sim::tick(m); }
    CAPTURE(ms);
    CHECK(m.control.fault == (ms <= 250 ? Fault::None : Fault::Valve));
    CHECK(m.deliveredG == doctest::Approx(59.94 + 6 * s.valveCloseS));
  }
}

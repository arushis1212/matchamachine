#include "machine.h"
#include "doctest/doctest.h"

namespace {
sim::Machine run(sim::Settings settings, sim::Failure failure = sim::Failure::None) {
  auto m = sim::create(settings);
  m.failure = failure;
  while (m.control.stage < matcha::Stage::Done && m.ms < 430000) { sim::tick(m); }
  REQUIRE(m.ms < 430000);
  return m;
}
}

TEST_CASE("check the mass leaving the cassette against what arrived before filling") {
  for (const double offset : {-0.15, 0.15}) {
    for (bool cup : {true, false}) {
      sim::Settings settings{};
      if (cup) { settings.doseDriftG = offset; }
      else { settings.cassetteDriftG = offset; }
      auto m = run(settings);
      CHECK(m.control.fault == matcha::Fault::MassMismatch);
      CHECK(m.kettle.waterG == 0);
      CHECK(m.kettle.heatInJ == 0);
      CHECK(m.isolated);
    }
  }
}

TEST_CASE("retained tea and failed dry balance never advance to a water stage") {
  auto retained = run({}, sim::Failure::Retained);
  CHECK(retained.control.fault == matcha::Fault::MassMismatch);
  CHECK(retained.retainedG > 0.15);
  CHECK(retained.supplyG == 120);
  auto failed = run({}, sim::Failure::DryScaleLost);
  CHECK(failed.control.fault == matcha::Fault::Sensor);
  CHECK(failed.supplyG == 120);
}

TEST_CASE("a second reading cannot rule out coordinated errors") {
  sim::Settings s{};
  s.doseDriftG = 0.15;
  s.cassetteDriftG = -0.15;
  auto m = run(s);
  CHECK(m.control.stage == matcha::Stage::Done);
  CHECK(m.powderG < 1.90);
}

TEST_CASE("independent stream reading inhibits mixing after failed temperature delivery") {
  for (bool bias : {true, false}) {
    sim::Settings s{};
    if (bias) { s.probeBiasC = 3; }
    else { s.lineLossC = 6; }
    auto m = run(s);
    CHECK(m.control.fault == matcha::Fault::Stream);
    CHECK(m.deliveredG < 3);
    CHECK(m.liftMm == 70);
  }
  CHECK(run({}, sim::Failure::StreamLost).control.fault == matcha::Fault::Stream);
}

TEST_CASE("cold recipe needs chilled input and a physically separate heat inhibit") {
  sim::Settings s{};
  s.cold = true;
  s.thermal.wallJPerK = 119;
  CHECK(run(s).control.fault == matcha::Fault::Temperature);
  for (double inlet : {5.0, 8.0, 10.0}) {
    s.inletC = inlet;
    auto m = run(s);
    CAPTURE(inlet); CAPTURE(m.control.fault); CAPTURE(m.minimumStreamC); CAPTURE(m.maximumStreamC);
    CHECK(m.control.stage == matcha::Stage::Done);
    CHECK(m.kettle.heatInJ == 0);
    CHECK(m.minimumStreamC >= 5);
    CHECK(m.maximumStreamC <= 18);
    CHECK(m.deliveredG >= 58);
    CHECK(m.deliveredG <= 62);
    CHECK(m.ms < 120000);
    CHECK(m.ms > 80000);
  }
}

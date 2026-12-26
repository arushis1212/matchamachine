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

TEST_CASE("a frozen sample clock cannot extend a heat demand") {
  sim::Machine m{};
  for (int n=0; n<10000; ++n) { sim::tick(m); }
  REQUIRE(m.control.out.heat > 0);
  m.ms = m.control.previous;
  sim::tick(m);
  CHECK(m.control.fault == matcha::Fault::Time);
  CHECK(m.appliedDuty == 0);
}

TEST_CASE("late powder must be caught before heat or valve release") {
  for (auto when : {matcha::Stage::Fill, matcha::Stage::Coast}) {
    sim::Machine m{};
    while (m.control.stage < when && m.ms < 430000) { sim::tick(m); }
    REQUIRE(m.control.stage == when);
    m.chargeG -= 0.15;
    m.powderG += 0.15;
    while (m.control.stage < matcha::Stage::Done && m.ms < 430000) { sim::tick(m); }
    CHECK(m.control.fault == matcha::Fault::MassMismatch);
    CHECK(m.deliveredG == 0);
    if (when == matcha::Stage::Fill) { CHECK(m.kettle.heatInJ == 0); }
  }
}

TEST_CASE("outlet observations cover the closing tail and delayed final samples") {
  for (double delay : {0.0, 0.20}) {
    sim::Settings s{};
    s.valveCloseS = delay;
    auto m = sim::create(s);
    while (m.control.stage < matcha::Stage::VerifyPour && m.ms < 430000) { sim::tick(m); }
    REQUIRE(m.control.stage == matcha::Stage::VerifyPour);
    m.failure = sim::Failure::StreamLost;
    sim::tick(m);
    CHECK(m.control.fault == matcha::Fault::Stream);
    CHECK(m.isolated);
  }
}

TEST_CASE("removing the cup counts residual valve discharge outside the cup") {
  sim::Settings s{};
  s.valveCloseS = 0.25;
  auto m = run(s, sim::Failure::CupRemoved);
  for (int i=0; i<50; ++i) { sim::tick(m); }
  CHECK(m.missedCupG == doctest::Approx(1.5));
  CHECK(m.deliveredG + m.missedCupG + m.kettle.waterG + m.supplyG == doctest::Approx(120));
}

TEST_CASE("chilled operation relies on an independent open heat circuit even with a short") {
  sim::Settings s{};
  s.cold = true;
  s.inletC = 8;
  auto m = run(s, sim::Failure::StuckOn);
  CHECK(m.coldInhibitTested);
  CHECK(m.kettle.heatInJ == 0);
  CHECK(m.control.stage == matcha::Stage::Done);
}

TEST_CASE("the endpoint must arrive at a plausible time and stay asserted") {
  for (auto stage : {matcha::Stage::Lower, matcha::Stage::Raise}) {
    for (bool early : {true, false}) {
      sim::Machine m{};
      while (m.control.stage < stage && m.ms < 430000) { sim::tick(m); }
      REQUIRE(m.control.stage == stage);
      const bool down = stage == matcha::Stage::Lower;
      sim::tick(m);
      if (early) { m.liftMm = down ? 0 : 70; }
      else {
        while (m.control.stage == stage && (down ? m.liftMm>0 : m.liftMm<70)) { sim::tick(m); }
        sim::tick(m);
        CHECK(m.control.out.lift == 0);
        CHECK(m.control.stage == stage);
        m.liftMm = 35;
      }
      sim::tick(m);
      CHECK(m.control.fault == matcha::Fault::Lift);
      CHECK(m.isolated);
    }
  }
}

TEST_CASE("another biased instrument can conceal poor stream delivery") {
  sim::Settings s{};
  s.lineLossC = 6;
  s.streamBiasC = 5;
  auto m = run(s);
  CHECK(m.control.stage == matcha::Stage::Done);
  CHECK(m.maximumStreamC < 78);
}

TEST_CASE("admission uses indicated fixture mass before any dose or tare") {
  for (double cup : {207.7, 222.0, 236.7}) {
    sim::Settings s{};
    s.emptyCupG = cup;
    auto m = run(s);
    CHECK(m.control.fault == matcha::Fault::Cup);
    CHECK(m.dispensedG == 0);
    CHECK(m.supplyG == 120);
  }
  for (double dry : {700.0, 795.0, 900.0}) {
    sim::Settings s{};
    s.emptyCassetteG = dry;
    auto m = run(s);
    if (dry == 700) {
      CHECK(m.control.stage == matcha::Stage::Done);
      CHECK(m.control.cassetteTare == doctest::Approx(706).epsilon(0.0001));
    } else {
      CHECK(m.control.fault == matcha::Fault::MassMismatch);
      CHECK(m.dispensedG == 0);
    }
  }
}

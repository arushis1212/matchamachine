// The simulated kettle is only useful if its physics is right: energy must balance and hazards must be real.
#include "kettle.h"

#include <cmath>

#include "doctest/doctest.h"

using namespace sim;

namespace {
constexpr double DT = 0.01;

Kettle run(Kettle kettle, const KettleInputs& in, const KettleParams& params, double seconds) {
  const auto steps = std::lround(seconds / DT);
  for (long i = 0; i < steps; ++i) { kettle = stepKettle(kettle, in, params, DT); }
  return kettle;
}

double secondsToReach(double targetC, Kettle kettle, const KettleInputs& in, const KettleParams& params) {
  double t = 0;
  for (; t < 1200 && kettle.waterC < targetC; t += DT) { kettle = stepKettle(kettle, in, params, DT); }
  return t;
}

double storedJ(const Kettle& k, const KettleParams& p) {
  return k.heaterC * p.heaterJPerK + k.wallC * p.wallJPerK + k.waterC * k.waterG * WATER_J_PER_G_K;
}
}  // namespace

TEST_CASE("kettle: heat put in equals heat stored plus heat lost") {
  const KettleParams params{};
  const Kettle cold = coldKettle(80.0, 20.0);
  const Kettle hot = run(cold, {1.0, 0, 20, 0, 20}, params, 60.0);
  const double gained = storedJ(hot, params) - storedJ(cold, params);
  CHECK(hot.heatInJ == doctest::Approx(params.heaterWatts * 60.0).epsilon(0.001));
  CHECK(gained + hot.heatLostJ == doctest::Approx(hot.heatInJ).epsilon(0.002));
}

TEST_CASE("kettle: heating time sits between the ideal and twice the ideal") {
  const KettleParams params{};
  const double ideal = 80.0 * WATER_J_PER_G_K * 60.0 / params.heaterWatts;  // no losses, no metal to warm
  const double actual = secondsToReach(80.0, coldKettle(80.0, 20.0), {1.0, 0, 20, 0, 20}, params);
  CHECK(actual > ideal);
  CHECK(actual < 2.0 * ideal);
}

TEST_CASE("kettle: water boils at 100 C and boils away; it never gets hotter") {
  const KettleParams params{};
  const Kettle boiled = run(coldKettle(80.0, 90.0), {1.0, 0, 20, 0, 20}, params, 120.0);
  CHECK(boiled.waterC <= 100.0 + 1e-9);
  CHECK(boiled.waterG < 80.0);
  CHECK(boiled.steamG == doctest::Approx(80.0 - boiled.waterG).epsilon(0.001));
}

TEST_CASE("kettle: heating it empty is dangerous, and quickly") {
  const KettleParams params{};
  const Kettle dry = run(coldKettle(0.0, 20.0), {1.0, 0, 20, 0, 20}, params, 60.0);
  // At 60 s even a lossless, isothermal 80 J/K assembly would only reach 170 C.
  CHECK(dry.heaterC > 180.0);
  CHECK(dry.wallProbeC < dry.wallC);
  CHECK(storedJ(dry, params) + dry.heatLostJ ==
        doctest::Approx(20.0 * (params.heaterJPerK + params.wallJPerK) + 12000.0));
  const Kettle later = run(dry, {1.0, 0, 20, 0, 20}, params, 20.0);
  CHECK(later.wallC > 180.0);
  CHECK(dry.heaterC > dry.wallC);
}

TEST_CASE("kettle: cools towards the room and never past it") {
  const KettleParams params{};
  Kettle kettle = coldKettle(80.0, 20.0);
  kettle.waterC = 80.0;
  const Kettle later = run(kettle, {0, 0, 20, 0, 22}, params, 600.0);
  CHECK(later.waterC < 80.0);
  const Kettle muchLater = run(later, {0, 0, 20, 0, 22}, params, 40000.0);
  CHECK(muchLater.waterC == doctest::Approx(22.0).epsilon(0.02));
}

TEST_CASE("kettle: cold water in and hot water out keep the books straight") {
  const KettleParams params{};
  Kettle kettle = coldKettle(50.0, 20.0);
  kettle.waterC = 80.0;
  const Kettle filled = run(kettle, {0, 5.0, 20.0, 0, 20}, params, 10.0);  // 50 g at 20 C
  CHECK(filled.waterG == doctest::Approx(100.0).epsilon(0.002));
  CHECK(filled.waterC < 50.0);  // some heat went into the cold wall
  CHECK(storedJ(filled, params) + filled.heatLostJ ==
        doctest::Approx(storedJ(kettle, params) + 50.0 * 20.0 * WATER_J_PER_G_K));
  KettleParams insulated = params;
  insulated.wallToWaterWPerK = insulated.waterToRoomWPerK = 0;
  const Kettle mixed = run(kettle, {0, 5, 20, 0, 20}, insulated, 10.0);
  CHECK(mixed.waterC == doctest::Approx(50.0));
  const Kettle drained = run(filled, {0, 0, 20.0, 50.0, 20}, params, 5.0);
  CHECK(drained.waterG == doctest::Approx(0.0).epsilon(1e-6));  // cannot go negative
}

TEST_CASE("kettle: the probe lags the water, as a steel-sheathed one does") {
  const KettleParams params{};
  Kettle kettle = coldKettle(80.0, 20.0);
  kettle.waterC = 80.0;
  const Kettle soon = run(kettle, {0, 0, 20, 0, 20}, params, 1.0);
  CHECK(soon.probeC < soon.waterC - 20.0);
  const Kettle later = run(kettle, {0, 0, 20, 0, 20}, params, 30.0);
  CHECK(std::fabs(later.probeC - later.waterC) < 1.0);
}

TEST_CASE("kettle: steam carries sensible and latent heat away") {
  const KettleParams p{};
  const Kettle start = coldKettle(60, 95);
  const Kettle end = stepKettle(start, {1, 0, 20, 0, 20}, p, 120);
  REQUIRE(end.steamG > 0);
  CHECK(end.waterG + end.steamG == doctest::Approx(60));
  CHECK(storedJ(end, p) + end.heatLostJ == doctest::Approx(storedJ(start, p) + end.heatInJ));
}

TEST_CASE("kettle: refill ignores stale temperature after draining") {
  const KettleParams p{};
  const Kettle empty = stepKettle(coldKettle(1, 90), {0, 0, 20, 200, 90}, p, DT);
  REQUIRE(empty.waterG == 0);
  const Kettle filled = stepKettle(empty, {0, 10, 15, 0, 20}, p, DT);
  CHECK(filled.waterG == doctest::Approx(0.1));
  CHECK(filled.waterC == doctest::Approx(15).epsilon(0.01));
}

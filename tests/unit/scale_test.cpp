// The scale under the bowl: weighs the powder and the water, and notices when the bowl is lifted away.
#include "core/scale.h"

#include <random>

#include "doctest/doctest.h"

using namespace matcha;

namespace {
constexpr ScaleSpec SPEC{};
constexpr std::uint32_t SAMPLE_MS = 12;  // the converter runs at 80 samples a second

std::int32_t countsFor(double grams) {
  return SPEC.zeroCounts + static_cast<std::int32_t>(grams / static_cast<double>(SPEC.gramsPerCount));
}

struct Rig {
  ScaleState state{};
  std::uint32_t nowMs = 0;
  std::mt19937 rng{42};

  void feed(double grams, int samples, double noiseG = 0.0) {
    std::normal_distribution<double> noise(0.0, noiseG > 0.0 ? noiseG : 1e-9);
    for (int i = 0; i < samples; ++i) {
      nowMs += SAMPLE_MS;
      state = updateScale(state, {countsFor(grams + noise(rng)), true, nowMs}, SPEC);
    }
  }
  void feedRaw(std::int32_t counts) {
    nowMs += SAMPLE_MS;
    state = updateScale(state, {counts, true, nowMs}, SPEC);
  }
  void silence(std::uint32_t ms) {
    nowMs += ms;
    state = updateScale(state, {0, false, nowMs}, SPEC);
  }
};
}  // namespace

TEST_CASE("scale: converts counts to grams using the calibration") {
  Rig rig;
  rig.feed(350.0, 40);
  CHECK(static_cast<double>(rig.state.steadyG) == doctest::Approx(350.0).epsilon(0.0005));
  CHECK(rig.state.health == ScaleHealth::Ok);
}

TEST_CASE("scale: the steady reading averages noise down to a few hundredths of a gram") {
  Rig rig;
  rig.feed(400.0, 200, 0.10);
  CHECK(static_cast<double>(rig.state.steadyG) == doctest::Approx(400.0).epsilon(0.0002));  // 0.08 g
}

TEST_CASE("scale: one corrupted sample does not move the reading") {
  Rig rig;
  rig.feed(400.0, 40);
  rig.feedRaw(countsFor(900.0));
  CHECK(static_cast<double>(rig.state.quickG) == doctest::Approx(400.0).epsilon(0.0005));
  rig.feed(400.0, 1);
  CHECK(static_cast<double>(rig.state.quickG) == doctest::Approx(400.0).epsilon(0.0005));
}

TEST_CASE("scale: the quick reading follows a lifted bowl within a tenth of a second") {
  Rig rig;
  rig.feed(420.0, 40);
  rig.feed(0.0, 8);  // 96 ms
  CHECK(rig.state.quickG < 5.0F);
}

TEST_CASE("scale: reports settled only once the weight stops changing") {
  Rig rig;
  rig.feed(400.0, 40);
  CHECK(rig.state.isSettled);
  for (int i = 0; i < 20; ++i) { rig.feed(400.0 + 0.1 * i, 1); }
  CHECK_FALSE(rig.state.isSettled);
  rig.feed(402.0, 40);
  CHECK(rig.state.isSettled);
}

TEST_CASE("scale: is not settled before it has a full window of samples") {
  Rig rig;
  rig.feed(400.0, 5);
  CHECK_FALSE(rig.state.isSettled);
}

TEST_CASE("scale: silence from the converter is a fault, and it recovers when samples return") {
  Rig rig;
  rig.feed(400.0, 40);
  rig.silence(SPEC.timeoutMs + 1);
  CHECK(rig.state.health == ScaleHealth::NotResponding);
  CHECK_FALSE(rig.state.isSettled);
  rig.feed(400.0, 40);
  CHECK(rig.state.health == ScaleHealth::Ok);
}

TEST_CASE("scale: a converter pinned at either rail is an overload or a broken wire") {
  Rig rig;
  rig.feed(400.0, 40);
  for (int i = 0; i < 4; ++i) { rig.feedRaw(0x7FFFFF); }
  CHECK(rig.state.health == ScaleHealth::Saturated);
  Rig other;
  other.feed(400.0, 40);
  for (int i = 0; i < 4; ++i) { other.feedRaw(-0x800000); }
  CHECK(other.state.health == ScaleHealth::Saturated);
}

TEST_CASE("scale: the millisecond clock may wrap around without raising a fault") {
  Rig rig;
  rig.nowMs = 0xFFFFFFFFU - 200U;
  rig.feed(400.0, 60);
  CHECK(rig.state.health == ScaleHealth::Ok);
  CHECK(rig.state.isSettled);
}

TEST_CASE("scale: prolonged saturation cannot overflow its fault counter") {
  ScaleState state{};
  for (int i = 0; i < 1000; ++i) {
    state = updateScale(state, {INT32_MIN, true, 0}, SPEC);
  }
  CHECK(state.health == ScaleHealth::Saturated);
  CHECK(state.railedInARow == 3);
}

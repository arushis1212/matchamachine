#pragma once
// Turns raw load-cell counts into two readings: a quick one for pouring water and catching a lifted bowl,
// and a steady one for weighing a couple of grams of powder.

#include <array>
#include <cstdint>

namespace matcha {

constexpr int SCALE_WINDOW = 32;  // 0.4 s at 80 samples a second

struct ScaleSpec {
  std::int32_t zeroCounts = 84000;          // per-machine calibration
  float gramsPerCount = 1.0F / 2000.0F;     // per-machine calibration
  float settledDriftG = 0.05F;              // older and newer half of the window agree this closely
  std::uint32_t timeoutMs = 300;
};

struct ScaleSample {
  std::int32_t counts;
  bool isFresh;  // false when the converter had nothing new
  std::uint32_t nowMs;
};

enum class ScaleHealth : std::uint8_t { Starting, Ok, NotResponding, Saturated };

struct ScaleState {
  std::array<float, SCALE_WINDOW> window{};
  std::array<float, 2> previous{};  // the last two raw readings, for rejecting one-sample glitches
  int count = 0;                    // samples in the window
  int next = 0;                     // where the next one goes
  int railedInARow = 0;
  std::uint32_t lastFreshMs = 0;
  float quickG = 0.0F;
  float steadyG = 0.0F;
  bool isSettled = false;
  ScaleHealth health = ScaleHealth::Starting;
};

ScaleState updateScale(const ScaleState& before, const ScaleSample& sample, const ScaleSpec& spec);

}  // namespace matcha

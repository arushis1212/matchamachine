#include "core/scale.h"

#include <algorithm>
#include <cmath>

namespace matcha {

namespace {
constexpr int QUICK_SAMPLES = 4;
constexpr int RAILED_LIMIT = 3;
constexpr std::int32_t RAIL_HIGH = 0x7FFFFF;
constexpr std::int32_t RAIL_LOW = -0x800000;

float medianOf3(float a, float b, float c) {
  return std::max(std::min(a, b), std::min(std::max(a, b), c));
}

// Mean of `length` samples, starting `skip` samples back from the newest.
float meanOfRecent(const ScaleState& state, int skip, int length) {
  float sum = 0.0F;
  for (int i = 0; i < length; ++i) {
    const int index = (state.next - 1 - skip - i + 2 * SCALE_WINDOW) % SCALE_WINDOW;
    sum += state.window[static_cast<std::size_t>(index)];
  }
  return sum / static_cast<float>(length);
}

ScaleState withoutHistory(const ScaleState& before, ScaleHealth health) {
  ScaleState after{};
  after.quickG = before.quickG;
  after.steadyG = before.steadyG;
  after.lastFreshMs = before.lastFreshMs;
  after.railedInARow = before.railedInARow;
  after.health = health;
  return after;
}

ScaleState withReading(const ScaleState& before, float grams, const ScaleSpec& spec) {
  const bool isFirst = before.count == 0;
  const float clean = isFirst ? grams : medianOf3(before.previous[0], before.previous[1], grams);

  ScaleState after = before;
  after.previous = isFirst ? std::array<float, 2>{grams, grams} : std::array<float, 2>{before.previous[1], grams};
  after.window[static_cast<std::size_t>(before.next)] = clean;
  after.next = (before.next + 1) % SCALE_WINDOW;
  after.count = std::min(before.count + 1, SCALE_WINDOW);

  constexpr int HALF = SCALE_WINDOW / 2;
  after.quickG = meanOfRecent(after, 0, std::min(after.count, QUICK_SAMPLES));
  after.steadyG = meanOfRecent(after, 0, after.count);
  const bool isFull = after.count == SCALE_WINDOW;
  const float drift = isFull ? std::fabs(meanOfRecent(after, 0, HALF) - meanOfRecent(after, HALF, HALF)) : 0.0F;
  after.isSettled = isFull && drift <= spec.settledDriftG;
  after.health = ScaleHealth::Ok;
  return after;
}
}  // namespace

ScaleState updateScale(const ScaleState& before, const ScaleSample& sample, const ScaleSpec& spec) {
  if (!sample.isFresh) {
    const bool isSilent = sample.nowMs - before.lastFreshMs > spec.timeoutMs;  // unsigned: survives clock wrap
    return isSilent ? withoutHistory(before, ScaleHealth::NotResponding) : before;
  }

  ScaleState current = before;
  current.lastFreshMs = sample.nowMs;
  const bool isRailed = sample.counts >= RAIL_HIGH || sample.counts <= RAIL_LOW;
  current.railedInARow = isRailed ? std::min(before.railedInARow, RAILED_LIMIT - 1) + 1 : 0;
  if (current.railedInARow >= RAILED_LIMIT) { return withoutHistory(current, ScaleHealth::Saturated); }

  const float grams = static_cast<float>(static_cast<std::int64_t>(sample.counts) - spec.zeroCounts) * spec.gramsPerCount;
  return withReading(current, grams, spec);
}

}  // namespace matcha

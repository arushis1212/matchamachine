#include "core/ntc.h"

#include <cmath>

namespace matcha {

namespace {
constexpr float KELVIN = 273.15F;
constexpr float NOMINAL_KELVIN = 25.0F + KELVIN;
}  // namespace

TempReading readNtc(std::uint16_t adc, const NtcSpec& spec) {
  if (adc > spec.openAbove) { return {-KELVIN, SensorHealth::Open}; }
  if (adc < spec.shortedBelow) { return {-KELVIN, SensorHealth::Shorted}; }

  const float ratio = static_cast<float>(adc) / static_cast<float>(ADC_FULL_SCALE);
  const float ohms = spec.pullUpOhms * ratio / (1.0F - ratio);
  const float inverseKelvin = 1.0F / NOMINAL_KELVIN + std::log(ohms / spec.nominalOhms) / spec.beta;
  return {1.0F / inverseKelvin - KELVIN, SensorHealth::Ok};
}

}  // namespace matcha

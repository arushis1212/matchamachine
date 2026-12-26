#pragma once
// Thermistor maths. Turns a raw ADC count into a temperature, or into a reason not to trust it.

#include <cstdint>

namespace matcha {

constexpr std::uint16_t ADC_FULL_SCALE = 4095;  // 12-bit converter

enum class SensorHealth : std::uint8_t { Ok, Open, Shorted };

struct TempReading {
  float celsius;
  SensorHealth health;
};

// The thermistor sits between the ADC pin and ground, with pullUpOhms to the 3.3 V reference.
// 2.2 k gives about 30 ADC counts per degree around 80 C for the default model.
struct NtcSpec {
  float pullUpOhms = 2200.0F;
  float nominalOhms = 10000.0F;       // at 25 C
  float beta = 3950.0F;
  std::uint16_t openAbove = 3946;     // colder than about -10 C: a broken wire, not a kitchen
  std::uint16_t shortedBelow = 150;   // hotter than about 190 C: a short, not water
};

TempReading readNtc(std::uint16_t adc, const NtcSpec& spec);

}  // namespace matcha

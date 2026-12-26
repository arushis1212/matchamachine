// Water and heater temperature sensing: a 10 k NTC thermistor below a fixed pull-up, read by a 12-bit ADC.
#include "core/ntc.h"

#include <cmath>

#include "doctest/doctest.h"

using namespace matcha;

namespace {
constexpr NtcSpec SPEC{};  // the defaults: 10k sensor, 2.2k pull-up

std::uint16_t adcFor(double ohms) {
  const double ratio = ohms / (ohms + static_cast<double>(SPEC.pullUpOhms));
  return static_cast<std::uint16_t>(std::lround(ratio * ADC_FULL_SCALE));
}
}  // namespace

TEST_CASE("ntc: agrees with independently calculated ideal 10k/3950 values") {
  struct Row { double celsius, ohms; };
  // Round 10,000 exp(3950 (1/T - 1/298.15)) to whole ohms. T in kelvin.
  for (const Row row : {Row{25, 10000}, Row{50, 3588}, Row{60, 2486}, Row{70, 1760}, Row{80, 1270}, Row{90, 934}, Row{100, 698}}) {
    CAPTURE(row.celsius);
    const TempReading reading = readNtc(adcFor(row.ohms), SPEC);
    CHECK(reading.health == SensorHealth::Ok);
    CHECK(static_cast<double>(reading.celsius) == doctest::Approx(row.celsius).epsilon(0.001));
  }
}

TEST_CASE("ntc: a broken wire is a fault, never a cold reading") {
  CHECK(readNtc(4095, SPEC).health == SensorHealth::Open);
  CHECK(readNtc(4060, SPEC).health == SensorHealth::Open);
}

TEST_CASE("ntc: a shorted sensor is a fault, never a hot reading") {
  CHECK(readNtc(0, SPEC).health == SensorHealth::Shorted);
  CHECK(readNtc(60, SPEC).health == SensorHealth::Shorted);
}

TEST_CASE("ntc: temperature falls steadily as the ADC count rises, with no jumps") {
  float previous = 1000.0F;
  for (std::uint16_t adc = 0; adc <= ADC_FULL_SCALE; ++adc) {
    const TempReading reading = readNtc(adc, SPEC);
    if (reading.health != SensorHealth::Ok) { continue; }
    CHECK(std::isfinite(reading.celsius));
    CHECK(reading.celsius < previous);
    previous = reading.celsius;
  }
}

TEST_CASE("ntc: one ADC count is worth less than 0.1 degrees at brewing temperature") {
  const std::uint16_t at80 = adcFor(1270);
  const float step = readNtc(at80, SPEC).celsius - readNtc(static_cast<std::uint16_t>(at80 + 1), SPEC).celsius;
  CHECK(step < 0.1F);
}

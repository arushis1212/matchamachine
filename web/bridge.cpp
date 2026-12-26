// A small read-only observation buffer for the browser and reproducible study runner.
#include "machine.h"

#include <array>
#include <cmath>

namespace {
sim::Machine machine{};
std::array<double, 26> values{};
}

extern "C" {
__attribute__((export_name("begin")))
int begin(int failure, double inlet, double watts, double rate, double bias, double loss, int setup, int cold) {
  if (cold < 0 || cold > 1 || setup < 0 || setup > 8 || failure < 0 || failure > static_cast<int>(sim::Failure::StreamLost) ||
      !(inlet >= 5 && inlet <= 35 && watts >= 140 && watts <= 220 &&
        rate >= 0.1 && rate <= 1 && bias >= -5 && bias <= 5 && loss >= 0 && loss <= 10)) {
    return 0;
  }
  sim::Settings s{};
  s.inletC = inlet;
  s.cold = cold == 1;
  s.thermal.heaterWatts = watts;
  s.powderGps = rate;
  s.probeBiasC = bias;
  s.lineLossC = loss;
  if (setup > 0) { s.thermal.wallJPerK = 119; }
  if (setup == 2) { s.thermal.heaterToWallWPerK = 3.4 * 3.14159265 * 60 * 11 / 11700; }
  if (setup == 3) { s.doseDriftG = 0.15; }
  if (setup == 4) { s.doseDriftG = -0.15; }
  if (setup == 5) { s.doseDriftG = 0.15; s.cassetteDriftG = -0.15; }
  if (setup == 6) { s.emptyCupG = 222; }
  if (setup == 7) { s.emptyCassetteG = 900; }
  if (setup == 8) { s.emptyCassetteG = 700; }
  machine = sim::create(s);
  machine.failure = static_cast<sim::Failure>(failure);
  return 1;
}

__attribute__((export_name("advance")))
const double* advance(int count) {
  auto& m = machine;
  const auto initial = m.control.stage;
  for (int n = 0; n < count && n < 100 && initial == m.control.stage; ++n) { sim::tick(m); }
  values = {static_cast<double>(m.ms), static_cast<double>(m.control.stage),
            static_cast<double>(m.control.fault), m.powderG, m.deliveredG, m.kettle.waterG,
            m.kettle.waterC, m.kettle.wallC, m.kettle.probeC + m.settings.probeBiasC,
            m.kettle.heatInJ, m.rpm, m.liftMm, m.minimumStreamC, m.maximumStreamC,
            m.deliveredG > 0 ? m.streamHeat / m.deliveredG : 0, m.peakWallC,
            m.control.dose, m.control.cassetteLoss, m.kettle.heaterC, m.retainedG,
            m.cupScale.steadyG, m.dryScale.steadyG, m.appliedDuty, m.spilledG, m.missedCupG,
            m.isolated ? 1.0 : 0.0};
  return values.data();
}
}

// Fixed resistance sensitivity. These points do not bound a physical heater.
#include "machine.h"
#include <algorithm>
#include <cmath>
#include <cstdio>

namespace {
bool trial(double wall, double inlet, double bond, double nominal, double line) {
  sim::Settings s{};
  s.inletC = inlet;
  auto& p = s.thermal;
  p.wallJPerK = wall;
  p.heaterToWallWPerK = bond;
  p.heaterWatts = nominal * line * line;
  auto m = sim::create(s);
  double peak = s.roomC;
  unsigned terminal = 0;
  while (m.ms < 460000) {
    sim::tick(m);
    peak = std::max(peak, m.kettle.heaterC);
    if (m.control.stage >= matcha::Stage::Done && !terminal) { terminal = m.ms; }
    if (terminal && m.ms - terminal >= 30000) { break; }
  }
  if (!terminal || !std::isfinite(peak) || !m.isolated) { return false; }
  const bool ok = m.control.stage == matcha::Stage::Done &&
      std::abs(m.powderG - 2) <= 0.1 && std::abs(m.deliveredG - 60) <= 2 &&
      m.minimumStreamC >= 78 && m.maximumStreamC <= 82;
  std::printf("%.0f,%.0f,%.3f,%.0f,%.2f,%.2f,%.2f,%u,%s,%.1f,%.1f,%.2f,%.2f\n",
              wall, inlet, bond, nominal, line * 24, p.heaterWatts, terminal * 0.001,
              static_cast<unsigned>(m.control.fault), ok ? "yes" : "no",
              static_cast<double>(m.control.energyJ), m.kettle.heatInJ, peak, m.peakWallC);
  return true;
}
}  // namespace

int main() {
  std::puts("wall_J_K,inlet_C,bond_W_K,nominal_W,line_V,actual_W,terminal_s,fault_id,delivery_goals,"
            "command_J,input_J,peak_element_C,peak_wall_C");
  const double narrow = 3.4 * 3.14159265 * 60 * 11 / 11700;
  for (const double nominal : {140., 160., 180., 200.}) {
    for (const double bond : {narrow, 1.7, 2.6, 3.4, 4.5, 6., 8.}) {
      for (const double wall : {119., 150.}) {
        for (const double inlet : {12., 20.}) {
          for (const double line : {0.97, 1., 1.03}) {
            if (!trial(wall, inlet, bond, nominal, line)) { return 1; }
          }
        }
      }
    }
  }
}

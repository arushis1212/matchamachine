// Engineering sensitivity cases, separate from the regression acceptance envelope.
#include "machine.h"
#include <algorithm>
#include <cstdio>
#include <cmath>

namespace {
struct Case {
  const char* label;
  double wallJPerK, bondWPerK, power = 200, inlet = 20, valve = 6, delay = 0, driftG = 0;
};
constexpr double areaRatio = 3.14159265 * 60 * 11 / 11700;
constexpr double narrow = 3.4 * areaRatio;
constexpr Case cases[] = {
  {"reference", 45, 3.4},
  {"shell only", 119, 3.4},
  {"shell plus allowance", 150, 3.4},
  {"cold lower power", 119, 3.4, 188, 12},
  {"shell reduced coupling", 119, 1.7},
  {"shell area scaled bond", 119, narrow},
  {"narrow bond low power", 119, narrow, 140},
  {"slow gravity flow", 119, 3.4, 200, 20, 3.5},
  {"fast valve with delay", 119, 3.4, 200, 20, 8, 0.25},
  {"positive dose drift", 119, 3.4, 200, 20, 6, 0, 0.15},
  {"negative dose drift", 119, 3.4, 200, 20, 6, 0, -0.15}
};
}  // namespace

int main() {
  std::puts("case,wall_J_K,bond_W_K,power_W,inlet_C,flow_g_s,close_delay_s,dose_drift_g,result,fault_id,"
            "terminal_s,max_heater_C,max_wall_C,energy_J,tea_g,water_g,min_stream_C,max_stream_C,delivery_goals");
  for (const auto& c : cases) {
    sim::Settings s{};
    s.thermal.wallJPerK = c.wallJPerK;
    s.thermal.heaterToWallWPerK = c.bondWPerK;
    s.thermal.heaterWatts = c.power;
    s.inletC = c.inlet;
    s.valveGps = c.valve;
    s.valveCloseS = c.delay;
    s.doseDriftG = c.driftG;
    auto m = sim::create(s);
    double peak = 0;
    while (m.control.stage < matcha::Stage::Done && m.ms < 430000) {
      sim::tick(m);
      peak = std::max(peak, m.kettle.heaterC);
    }
    if (m.ms >= 430000) { return 1; }
    const bool completed = m.control.stage == matcha::Stage::Done;
    const bool meets = completed && std::abs(m.powderG - 2) <= 0.10 &&
                       std::abs(m.deliveredG - 60) <= 2 && m.minimumStreamC >= 78 && m.maximumStreamC <= 82;
    std::printf("%s,%.1f,%.3f,%.0f,%.0f,%.1f,%.2f,%.2f,%s,%u,%.2f,%.2f,%.2f,%.1f,%.3f,%.2f,",
          c.label, c.wallJPerK, c.bondWPerK, c.power, c.inlet, c.valve, c.delay, c.driftG,
          completed ? "done" : "fault", static_cast<unsigned>(m.control.fault), m.ms * 0.001,
          peak, m.peakWallC, m.kettle.heatInJ, m.powderG, m.deliveredG);
    if (m.deliveredG > 0) { std::printf("%.2f,%.2f,", m.minimumStreamC, m.maximumStreamC); }
    else { std::printf(",,"); }
    std::puts(meets ? "yes" : "no");
  }
}

// Offline two-film study. The existing machine owns the entire control sequence.
// This adapter resolves two heat sources against its common wall temperature.
#include "machine.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdint>

namespace {
using matcha::Fault;
using matcha::Stage;
constexpr double dt = 0.01;

struct Film {
  double watts, conductance, capacity, temperature = 20, peak = 20;

  void advance(double duty, double wall) {
    temperature += dt * (watts * duty - conductance * (temperature - wall)) / capacity;
    peak = std::max(peak, temperature);
  }
};

struct Case {
  double wall, filmCapacity, bond, inlet, volts, factorA, factorB;
  bool weakA;
};

bool trial(const Case& c) {
  sim::Settings s{};
  s.inletC = c.inlet;
  const double watts = 75 * (c.volts / 24) * (c.volts / 24);
  Film a{watts * c.factorA, c.bond * (c.weakA ? 0.1 : 0.5), c.filmCapacity / 2};
  Film b{watts * c.factorB, c.bond / 2, c.filmCapacity / 2};
  auto& p = s.thermal;
  p.heaterWatts = a.watts + b.watts;
  p.heaterJPerK = a.capacity + b.capacity;
  p.heaterToWallWPerK = a.conductance + b.conductance;
  p.wallJPerK = c.wall;
  auto m = sim::create(s);
  // Equal, intact films reduce to exactly the stock one-heater equations.
  const bool symmetric = !c.weakA && c.factorA == c.factorB;
  auto reference = sim::create(s);
  std::uint32_t terminal = 0, heatStart = 0, heatEnd = 0;
  double minimumHeatMass = 1e6, maxWallProbe = s.roomC;
  const char* result = "unclassified";
  while (m.ms < 460000) {
    const auto stage = m.control.stage;
    const double wall = m.kettle.wallC;
    const double mass = m.kettle.waterG;
    // Gtot * (Teq - Tw) equals the sum of film-to-wall transfers for this tick.
    // The controller observes wall and water only. No film sensor is implied.
    const double weighted = a.conductance * a.temperature + b.conductance * b.temperature;
    m.kettle.heaterC = weighted / p.heaterToWallWPerK;
    const double oldAverage = (a.temperature + b.temperature) / 2;
    const double oldEquivalent = m.kettle.heaterC;
    sim::tick(m);
    if (m.appliedDuty > 0) {
      minimumHeatMass = std::min(minimumHeatMass, mass);
      if (mass < 70) { return false; }  // Reject any demand below the independent design floor.
    }
    a.advance(m.appliedDuty, wall);
    b.advance(m.appliedDuty, wall);
    if (symmetric) {
      sim::tick(reference);
      if (m.control.stage != reference.control.stage || m.control.fault != reference.control.fault ||
          std::abs(reference.kettle.heaterC - a.temperature) > 1e-7 ||
          std::abs(reference.kettle.waterC - m.kettle.waterC) > 1e-7 ||
          std::abs(reference.kettle.wallC - m.kettle.wallC) > 1e-7) {
        return false;
      }
    }
    // The stock single-state increment must equal the energy-weighted mean
    // increment of the two physical states, even when one contact degrades.
    const double deltaAverage = (a.temperature + b.temperature) / 2 - oldAverage;
    const double energyError = p.heaterJPerK * (m.kettle.heaterC - oldEquivalent - deltaAverage);
    if (!std::isfinite(energyError) || std::abs(energyError) > 1e-8 || m.kettle.steamG > 0) {
      return false;
    }
    maxWallProbe = std::max(maxWallProbe, m.kettle.wallProbeC);
    if (stage != Stage::Heat && m.control.stage == Stage::Heat) { heatStart = m.ms; }
    if (stage == Stage::Heat && m.control.stage != Stage::Heat) { heatEnd = m.ms; }
    if (m.control.stage >= Stage::Done && !terminal) {
      terminal = m.ms;
      if (m.control.stage == Stage::Done) { result = "done"; }
      else if (m.control.fault == Fault::Heater && stage == Stage::Heat) {
        const auto age = heatEnd - heatStart;
        if (age > 225000) { result = "timeout"; }
        else if (m.control.energyJ > 39990) { result = "command"; }
        else if (age <= 30020) { result = "rise"; }
        else { result = "heater"; }
      } else if (m.control.fault == Fault::Stream) { result = "stream"; }
      else if (m.control.fault == Fault::Temperature) { result = "temperature"; }
    }
    if (terminal && m.ms - terminal >= 30000) { break; }
  }
  if (!terminal || !heatStart || heatEnd <= heatStart || !m.isolated || minimumHeatMass > 84 ||
      m.ms - terminal != 30000 || !std::isfinite(m.kettle.heatInJ)) {
    return false;
  }
  const bool delivered = m.control.stage == Stage::Done && std::abs(m.powderG - 2) <= 0.1 &&
      std::abs(m.deliveredG - 60) <= 2 && m.minimumStreamC >= 78 && m.maximumStreamC <= 82;
  const char* state = c.factorB == 0 ? "open_b" : c.weakA ? "weak_a" : "paired";
  std::printf("%s,%.0f,%.0f,%.1f,%.0f,%.2f,%.1f,%.1f,%.5f,%.5f,%.3f,%.3f,",
              state, c.wall, c.filmCapacity, c.bond, c.inlet, c.volts, c.factorA, c.factorB,
              a.watts, b.watts, a.conductance, b.conductance);
  std::printf("%.2f,%.2f,%s,%u,%s,%.1f,%.1f,%.3f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,",
              (heatEnd - heatStart) * 0.001, terminal * 0.001, result,
              static_cast<unsigned>(m.control.fault), delivered ? "yes" : "no",
              static_cast<double>(m.control.energyJ), m.kettle.heatInJ, minimumHeatMass,
              a.peak, b.peak, m.peakWallC, maxWallProbe, m.peakWaterC, m.deliveredG);
  if (m.deliveredG > 0) { std::printf("%.2f,%.2f", m.minimumStreamC, m.maximumStreamC); }
  else { std::printf(","); }
  std::putchar('\n');
  return true;
}
}  // namespace

int main() {
  std::puts("case,wall_J_K,films_J_K,nominal_bond_W_K,inlet_C,line_V,a_factor,b_factor,"
            "a_W,b_W,a_W_K,b_W_K,heat_s,terminal_s,result,fault_id,delivery_goals,command_J,"
            "input_J,min_heat_g,peak_a_C,peak_b_C,peak_wall_C,peak_wall_probe_C,peak_water_C,"
            "delivered_g,min_stream_C,max_stream_C");
  for (const double wall : {40., 65.}) {
    for (const double films : {15., 35.}) {
      for (const double bond : {2.9, 4., 6., 8.}) {
        for (const double inlet : {12., 20.}) {
          for (const double volts : {23.28, 24., 24.72}) {
            for (const double a : {0.9, 1., 1.1}) {
              if (!trial({wall, films, bond, inlet, volts, a, 0, false})) { return 1; }
              for (const double b : {0.9, 1., 1.1}) {
                for (const bool weak : {false, true}) {
                  if (!trial({wall, films, bond, inlet, volts, a, b, weak})) { return 1; }
                }
              }
            }
          }
        }
      }
    }
  }
  return 0;
}

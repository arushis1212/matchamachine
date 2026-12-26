// Invert the selection problem. What delivered heat and masses can this controller tolerate?
// No hardware interface, power rating or proposed change to control limits.
#include "machine.h"
#include <algorithm>
#include <cmath>
#include <cstdio>

namespace {
using matcha::Stage;
bool run(double wall, double element, double contact, double power, double room,
         double inlet, double loss) {
  sim::Settings s{};
  s.inletC = inlet;
  s.roomC = room;
  s.lineLossC = loss;
  auto& p = s.thermal;
  p.heaterWatts = power;
  p.heaterJPerK = element;
  p.heaterToWallWPerK = contact;
  p.wallJPerK = wall;
  auto m = sim::create(s);
  unsigned terminal = 0, heatMs = 0;
  double peak = room;
  while (m.ms < 460000) {
    if (m.control.stage == Stage::Heat) { heatMs += 10; }
    sim::tick(m);
    if (m.appliedDuty > 0 && m.kettle.waterG < 70) { return false; }
    peak = std::max(peak, m.kettle.heaterC);
    if (m.control.stage >= Stage::Done && !terminal) { terminal = m.ms; }
    if (terminal && m.ms - terminal >= 30000) { break; }
  }
  if (!terminal || !heatMs || !m.isolated || m.kettle.steamG > 0 ||
      !std::isfinite(peak) || !std::isfinite(m.kettle.heatInJ)) { return false; }
  const bool delivered = m.control.stage == Stage::Done && std::abs(m.powderG - 2) <= 0.1 &&
      std::abs(m.deliveredG - 60) <= 2 && m.minimumStreamC >= 78 && m.maximumStreamC <= 82;
  std::printf("%.2f,%.0f,%.0f,%.0f,%.0f,%.0f,%.0f,%u,%s,%.2f,%.1f,%.1f,%.2f,%.2f,",
              power, wall, element, contact, room, inlet, loss, static_cast<unsigned>(m.control.fault),
              delivered ? "yes" : "no", heatMs * 0.001, static_cast<double>(m.control.energyJ),
              m.kettle.heatInJ, peak, m.peakWallC);
  if (m.deliveredG > 0) { std::printf("%.3f,%.3f", m.minimumStreamC, m.maximumStreamC); }
  else { std::printf(","); }
  std::putchar('\n');
  return true;
}
}  // namespace

int main() {
  std::puts("full_W,wall_J_K,element_J_K,contact_W_K,room_C,inlet_C,line_loss_C,fault_id,"
            "delivery_goals,heat_s,command_J,input_J,peak_element_C,peak_wall_C,min_stream_C,max_stream_C");
  for (double watts : {169.362, 180., 190., 200., 210., 220., 233.398}) {
    for (double wall : {40., 65.}) {
      for (double element : {15., 35.}) {
        for (double contact : {4., 6., 8.}) {
          for (double room : {17., 25.}) {
            for (double inlet : {12., 20., 25.}) {
              for (double loss : {1., 2.}) {
                if (!run(wall, element, contact, watts, room, inlet, loss)) { return 1; }
              }
            }
          }
        }
      }
    }
  }
}
